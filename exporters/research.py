"""Compare rate cards, transcribe a list or export one video's comments."""
import argparse
import json
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import time
import uuid
from urllib.parse import urlsplit
from runner import run, save, fetch

TRANSCRIPT = ('py-channels-transcript','wechat_channels/videos/transcript/get','0.18')
COMMENTS = ('wechat-channels-api','wechat_channels/videos/comments/list','0.02')
RATES = 'douyin/xingtu/creators/rates/get'


def compare(cards, currency, format_name, settlement, budget):
    rows = []
    for creator, item in cards.items():
        for rate in item['rates']:
            if (item.get('currency'), rate.get('name'), rate.get('settlement')) != (currency, format_name, settlement):
                continue
            try:
                amount = Decimal(str(rate.get('amount')))
            except InvalidOperation:
                amount = None
            valid = amount is not None and amount.is_finite() and amount > 0
            reason = ('not_open' if rate.get('open') not in (True,'yes') else
                      'quote_required' if not valid else 'over_budget' if amount>budget else 'eligible')
            rows.append(dict(creator=creator, amount=str(amount) if valid else None,
                             currency=currency, decision=reason))
    return sorted(rows,key=lambda x:(x['decision']!='eligible',Decimal(x['amount'] or 'Infinity')))


def plan(kind, lines):
    entries=[]
    for value in lines:
        value=value.strip()
        if not value:
            continue
        if kind=='batch':
            u=urlsplit(value)
            if u.scheme!='https' or u.netloc!='weixin.qq.com' or not re.fullmatch('/sph/[a-zA-Z0-9_-]+/?',u.path):
                raise ValueError('Use public Channels share links')
            value='https://weixin.qq.com'+u.path.rstrip('/')
        elif not re.fullmatch('[0-9]{1,30}',value):
            raise ValueError('Invalid Xingtu creator ID')
        if value not in entries:
            entries.append(value)
    if not 1<=len(entries)<=50:
        raise ValueError('Choose 1 to 50 distinct inputs')
    return entries


def main(argv=None, send=fetch):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['batch','comments','rates'])
    p.add_argument('input',help='Text file of URLs or creator IDs, saved rate cards (.json), or a video ID for comments')
    p.add_argument('--out',type=Path,default=Path('research-output'))
    p.add_argument('--yes',action='store_true')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--pages',type=int,default=1)
    p.add_argument('--max-usd',type=Decimal)
    p.add_argument('--currency',default='CNY')
    p.add_argument('--format')
    p.add_argument('--settlement')
    p.add_argument('--budget',type=Decimal,help='Creator fee ceiling in the selected currency')
    a=p.parse_args(argv)
    if a.task=='rates' and not (a.format and a.settlement and a.budget and a.budget.is_finite() and a.budget>0):
        p.error('Specify --format, --settlement and positive --budget')
    def report(cards):
        print(json.dumps(compare(cards,a.currency,a.format,a.settlement,a.budget),ensure_ascii=False,indent=2))
    if a.task=='rates' and a.input.endswith('.json'):
        return report(json.loads(Path(a.input).read_text(encoding='utf8')))
    if a.task=='comments':
        if not re.fullmatch('[0-9]{1,30}',a.input) or not 1<=a.pages<=100:
            p.error('Provide one numeric video ID and 1–100 pages')
        entries=[a.input]
        total=Decimal(COMMENTS[2])*a.pages
    else:
        entries=plan(a.task,Path(a.input).read_text(encoding='utf-8-sig').splitlines())
        total=Decimal('0.04' if a.task=='rates' else TRANSCRIPT[2])*len(entries)
    print(f'{len(entries)} unique inputs. Maximum USD {total}.',flush=True)
    if not a.yes:
        print('Offline preview. Confirm with --yes --max-usd LIMIT')
        return
    if a.max_usd is None or not a.max_usd.is_finite() or total>a.max_usd:
        p.error('Plan exceeds the authorized USD budget')
    key=os.environ.get('ONEFEED_API_KEY','').strip()
    if not key:
        p.error('Set ONEFEED_API_KEY')
    if a.task=='comments':
        return run(COMMENTS,[a.input,'--pages',str(a.pages),'--out',str(a.out),'--yes']+(['--resume'] if a.resume else []),send)
    import hashlib
    digest=hashlib.sha256(json.dumps([a.task,entries,key]).encode()).hexdigest()
    state=a.out/'private-plan.json'
    if not a.resume:
        a.out.mkdir(mode=0o700)
        save(state,json.dumps(dict(digest=digest,start=time.time(),nonce=uuid.uuid4().hex,cards={},completed=0)))
    s=json.loads(state.read_text(encoding='utf8'))
    if digest!=s['digest']:
        p.error('Use the same task, inputs and key')
    for i,entry in enumerate(entries):
        if time.time()-s['start']>=23*3600:
            p.error('Checkpoint expired. Inspect billing before restarting.')
        if i<s['completed']:
            continue
        if a.task=='batch':
            dest=a.out/f'video-{i+1:03d}'
            if a.resume and i==s['completed'] and not dest.exists() and s.get('inflight')==i:
                p.error('Missing checkpoint. Inspect billing before restarting.')
            s['inflight']=i
            save(state,json.dumps(s))
            code=run(TRANSCRIPT,[entry,'--out',str(dest),'--yes']+(['--resume'] if dest.exists() else []),send)
            if code:
                return code
        else:
            body=send(RATES,{'id':entry},'0.04',s['nonce']+'-'+str(i),key,'douyin-xingtu-api')
            if body['code']!='ok':
                raise ValueError('No rate card')
            s['cards'][entry]=body['data']['item']
        s['completed']=i+1
        save(state,json.dumps(s))
    if a.task=='rates':
        report(s['cards'])


if __name__=='__main__':
    try:
        raise SystemExit(main())
    except (ValueError,OSError,KeyError,TypeError,InvalidOperation):
        raise SystemExit('Check formats and billing. Resume only with the original plan and private directory.')
