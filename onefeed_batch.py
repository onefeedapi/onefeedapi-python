"""One page per search and optional first-page comment samples. Offline by default."""
import argparse
import csv
import json
import math
import os
import uuid
from decimal import Decimal
from pathlib import Path
from onefeedapi import OneFeedAPI

PLATFORMS = dict(douyin='douyin.videos', rednote='xiaohongshu.notes',
                 youtube='youtube.videos', tiktok='tiktok.videos')


def write_json(path, data):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def collect(root, plan, client):
    # Atomic reservations deliberately block replay of uncertain requests.
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    manifest = root/'plan.json'
    if manifest.exists():
        if json.loads(manifest.read_text(encoding="utf8")) != plan:
            raise ValueError('Use a fresh directory for changed inputs')
    else:
        if any(root.iterdir()):
            raise ValueError('Use an empty output directory')
        with manifest.open('x',encoding='utf8') as f:
            json.dump(plan, f)

    def page(name, op, params):
        path = root/(name+'.json')
        if path.exists():
            return json.loads(path.read_text(encoding='utf8'))
        token = str(uuid.uuid4())
        try:
            with (root/(name+'.pending')).open('x') as f:
                f.write(token)
        except FileExistsError:
            raise RuntimeError('Uncertain prior call. Check usage before retrying '+name) from None
        response = client.call(op, params, max_price=plan['cap'], idempotency_key=token)
        rows = response['data']['items']
        if response.get('code','ok') != 'ok' or not isinstance(rows,list) or not all(isinstance(r,dict) for r in rows):
            raise ValueError('Unexpected response')
        write_json(path, rows)
        (root/(name+'.pending')).unlink()
        return rows

    records = []
    for platform in plan['platforms']:
        op = PLATFORMS[platform]
        posts = page(platform,op+'.search',{'query':plan['query']})
        unique = {}
        for post in posts:
            if post.get('id'):
                unique.setdefault(str(post['id']), post)
        for i,(ident,post) in enumerate(unique.items()):
            comments = None
            if i < plan['comments']:
                comments = page(platform+'-'+str(i),op+'.comments.list',{'id':ident})
            records.append(dict(platform=platform,post=post,comments=comments))
    return records


def cell(v):
    s = str(v) if v is not None else ''
    return "'"+s if s.lstrip().startswith(('=', '+', '-', '@')) or s.isdigit() and len(s)>14 else s


def reports(records, root, followers, likes, ratio):
    posts, comments = [], []
    for row in records:
        p, platform = row['post'], row['platform']
        if platform not in PLATFORMS or not p.get('id'):
            raise ValueError('Need platform and post.id')
        fans = (p.get('author') or {}).get('followers')
        count = (p.get('metrics') or {}).get('likes')
        valid = type(fans) is int and fans>0 and type(count) is int and count>=0
        score = count/fans if valid else None
        status = 'unknown' if not valid else ('match' if fans<=followers and count>=likes and score>=ratio else 'other')
        key = [platform,p['id']]
        sample = row.get('comments')
        posts.append(key+[p.get('title') or p.get('text'),fans,count,score,status,
                          len(sample) if sample is not None else None])
        for c in sample or []:
            comments.append(key+[c.get('id'),c.get('text') or c.get('content')])
    posts.sort(key=lambda r: (r[6]!='match',r[5] is None,-(r[5] or 0)))
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    for name,header,rows in [('posts','platform post_id title followers likes likes_per_follower status sampled_comments',posts),
                             ('comments','platform post_id comment_id text',comments)]:
        with (root/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.writer(f)
            writer.writerow(header.split())
            writer.writerows([cell(v) for v in r] for r in rows)
    write_json(root/'records.json',records)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--query')
    mode.add_argument('--saved', type=Path)
    mode.add_argument('--demo',action='store_true')
    p.add_argument('--platforms',default='douyin,rednote')
    p.add_argument('--comments',type=int,default=0,choices=range(11))
    p.add_argument('--cap',default='0.02')
    p.add_argument('--budget')
    p.add_argument('--yes',action='store_true')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--max-followers',type=int,default=10000)
    p.add_argument('--min-likes',type=int,default=500)
    p.add_argument('--ratio',type=float,default=0.2)
    args=p.parse_args()
    if min(args.max_followers,args.min_likes,args.ratio)<0 or not math.isfinite(args.ratio):
        p.error('Invalid thresholds')
    if args.query is not None:
        import re
        platforms=list(dict.fromkeys(args.platforms.split(',')))
        if not args.query.strip() or set(platforms)-PLATFORMS.keys():
            p.error('Specify a keyword and platforms from '+','.join(PLATFORMS))
        def money(value):
            if not re.fullmatch(r'[0-9]{1,7}(?:\.[0-9]{1,6})?',value or '') or Decimal(value)<=0:
                p.error('Positive USD amount required, up to six decimal places')
            return Decimal(value)
        calls=len(platforms)*(1+args.comments)
        ceiling=calls*money(args.cap)
        print(f'Up to {calls} requests, at most USD {ceiling}')
        if not args.yes:
            return
        if money(args.budget)<ceiling:
            p.error('Insufficient budget for the full plan')
        if not os.getenv('ONEFEED_API_KEY'):
            p.error('Set ONEFEED_API_KEY')
        plan=dict(platforms=platforms,query=args.query,comments=args.comments,cap=args.cap)
        records=collect(args.out,plan,OneFeedAPI())
    else:
        if args.yes:
            p.error('Use --yes only with --query')
        records=json.loads(args.saved.read_text(encoding='utf8')) if args.saved else [
            dict(platform='douyin',post=dict(id='a',title='Camp stove',author=dict(followers=1500),metrics=dict(likes=720)),comments=[dict(id='1',text='Can it boil a litre?')]),
            dict(platform='rednote',post=dict(id='b',title='Camp stove',metrics=dict(likes=1200)))]
        args.out.mkdir(parents=True,mode=0o700,exist_ok=False)
    reports(records,args.out,args.max_followers,args.min_likes,args.ratio)


if __name__=='__main__':
    main()
