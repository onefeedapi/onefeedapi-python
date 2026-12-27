"""Offline by default. A private run directory is the unit of budget and recovery."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit, parse_qs
from urllib.request import build_opener, HTTPRedirectHandler, Request
import uuid


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(route, params, cap, token, key, source):
    url = 'https://onefeedapi.com/v1/' + route + '?' + urlencode(params)
    headers = {'Authorization': 'Bearer ' + key, 'X-Max-Price': cap,
               'X-Source': source, 'Idempotency-Key': token}
    with build_opener(NoRedirect).open(Request(url, headers=headers), timeout=90) as res:
        return json.load(res)


def save(path, content):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf8', dir=path.parent,
                                     delete=False, newline='') as tmp:
        tmp.write(content)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


def safe(value):
    if isinstance(value, str) and re.match(r'^[\s\x00-\x1f]*[=+@＝＋＠－-]|^[\t\r\n]|^0\d+$|^\d{15,}$', value):
        return "'" + value
    return value


def export(folder, records, transcript):
    import io
    if transcript:
        item = records[-1]
        save(folder/'transcript.txt', item.get('text') or '')
        save(folder/'segments.json', json.dumps(item.get('segments', []), ensure_ascii=False, indent=2))
    else:
        out = io.StringIO(newline='')
        writer = csv.writer(out, quoting=csv.QUOTE_ALL)
        writer.writerow(['id','published_at','author','title','text','likes','url','views','views_quality'])
        for row in records:
            writer.writerow(map(safe, [row.get('id'), row.get('published_at'),
                (row.get('author') or {}).get('name'), row.get('title'), row.get('text'),
                (row.get('metrics') or {}).get('likes'), row.get('url'), row.get('views'), row.get('views_quality')]))
        save(folder/'export.csv', '\ufeff' + out.getvalue())


def run(spec, argv=None, send=fetch, sleep=time.sleep):
    source, route, cap = spec
    article = route.startswith('wechat_mp/')
    transcript = route.startswith('wechat_channels/videos/transcript/')
    parser = argparse.ArgumentParser(description='Preview a maximum USD budget offline. Use a fresh directory per run.')
    parser.add_argument('target', help='Public ID or supported share link')
    parser.add_argument('--out', type=Path, default=Path(source))
    parser.add_argument('--yes', action='store_true', help='Authorize this bounded plan')
    parser.add_argument('--resume', action='store_true')
    if not transcript:
        parser.add_argument('--pages', type=int, default=1)
    if article:
        parser.add_argument('--reads', type=int, default=0, help='Max article read-count lookups')
    a = parser.parse_args(argv)
    pages, reads = getattr(a,'pages',1), getattr(a,'reads',0)
    if not 1 <= pages <= 100 or not 0 <= reads <= 500:
        parser.error('Use 1–100 pages and 0–500 read lookups')
    from decimal import Decimal
    total = pages * Decimal(cap) + reads * Decimal('0.02')
    print(f'{source}: maximum USD {total} ({pages} × {cap}, {reads} read lookups × 0.02).')
    print('https://onefeedapi.com/en/console/?utm_source=pypi&utm_campaign=' + source)
    if not a.yes:
        print('Preview only. Add --yes to run.')
        return
    key = os.environ.get('ONEFEED_API_KEY','').strip()
    if not key:
        parser.error('Set ONEFEED_API_KEY locally')
    target = a.target.strip()
    if not target:
        parser.error('Missing target')
    by_link = target.startswith(('http://','https://'))
    if by_link and (article or route.startswith('bilibili/')):
        parser.error('Use the original account ID or BV number')
    folder = a.out
    state = folder/'private.json'
    plan = hashlib.sha256(json.dumps([spec,target,pages,reads,key]).encode()).hexdigest()
    if a.resume:
        s = json.loads(state.read_text(encoding='utf8'))
        if s['plan'] != plan or time.time() - s['start'] >= 23*3600:
            parser.error('Different plan/key or expired checkpoint. Check billing before starting over.')
    else:
        folder.mkdir(mode=0o700)
        s = dict(plan=plan, start=time.time(), nonce=uuid.uuid4().hex, rows=[], page=0,
                 cursor=None, job=None, wait=0, done=False, lookups=0, index=0, seq=0)

    def checkpoint():
        save(state, json.dumps(s, ensure_ascii=False))

    def request(path, params, limit):
        if time.time()-s['start'] >= 23*3600:
            raise ValueError('Expired')
        token = s['nonce']+'-'+str(s['seq'])
        response = send(path, params, limit, token, key, source)
        if response['code'] != 'ok':
            raise ValueError('Not successful')
        s['seq'] += 1
        return response

    checkpoint()
    params = {'url' if by_link else 'id':target}
    if transcript:
        for _ in range(40):
            if s['done']:
                break
            sleep(max(0, s['wait']-time.time()))
            item = request(route, {'job':s['job']} if s['job'] else params, cap)['data']['item']
            if item['status'] == 'processing':
                s['job'] = item['job']
                if not s['job']:
                    raise ValueError('Missing job')
                s['wait'] = time.time()+max(2,int(item.get('retry_after_seconds') or 5))
            elif item['status'] in ('done','complete'):
                s.update(rows=[item], done=True, job=None)
            else:
                raise ValueError('Unknown status')
            checkpoint()
        if not s['done']:
            print('Processing. Repeat with --resume --yes. Settlement is automatic.')
            return 2
    else:
        seen = {str(r['id']) for r in s['rows'] if r.get('id') is not None}
        while s['page'] < pages and not s['done']:
            q = dict(params, view='standard')
            if s['cursor']:
                q['cursor'] = s['cursor']
            result = request(route,q,cap)
            for row in result['data']['items']:
                if row.get('id') is not None:
                    if str(row['id']) in seen:
                        continue
                    seen.add(str(row['id']))
                s['rows'].append(row)
            cursor = result['page']['next_cursor']
            s.update(page=s['page']+1, done=not cursor or cursor==s['cursor'], cursor=cursor)
            checkpoint()
        while s['index'] < len(s['rows']) and s['lookups'] < reads:
            row = s['rows'][s['index']]
            url = row.get('url') or ''
            parts = urlsplit(url)
            if parts.hostname=='mp.weixin.qq.com' and set(parse_qs(parts.query)) >= {'__biz','mid','idx','sn'}:
                info = request('wechat_mp/articles/metrics',{'url':url},'0.02')['data']['item']
                row['views'] = (info.get('metrics') or {}).get('views')
                row['views_quality'] = next((v['kind'] for v in info.get('approximate') or []
                                             if v['field']=='metrics.views'),
                                            'exact' if row['views'] is not None else 'unavailable')
                s['lookups'] += 1
            else:
                row['views_quality'] = 'missing_long_link'
            s['index'] += 1
            checkpoint()
    export(folder,s['rows'],transcript)
    print(f"Saved {len(s['rows'])} records. Keep private.json confidential.")


def launch(spec):
    try:
        return run(spec)
    except HTTPError as exc:
        raise SystemExit(f'HTTP {exc.code}. Check billing and inputs before retrying with --resume.')
    except (OSError, URLError, ValueError, KeyError, TypeError, IndexError):
        raise SystemExit('Check your folder, input and billing. Resume an existing run with --resume and the same options.')
