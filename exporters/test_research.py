import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from research import plan, main, compare

class Research(unittest.TestCase):
    def test_filter(self):
        cards=json.loads(Path('cards.json').read_text())
        cards['E']=dict(currency='USD',rates=cards['A']['rates'])
        rows=compare(cards,'CNY','30s','flat',6000)
        self.assertEqual([r['decision'] for r in rows],['eligible','over_budget','quote_required'])

    def test_guard(self):
        with self.assertRaises(ValueError):
            plan('batch',['https://weixin.qq.com.example.org/sph/EXAMPLE'])
        for argv in [['batch','links.txt'],['comments','123']]:
            main(argv,lambda *_: self.fail())
            with self.assertRaises(SystemExit):
                main(argv+['--yes','--max-usd','0.001'],lambda *_: self.fail())

    @patch.dict(os.environ,ONEFEED_API_KEY='fixture')
    def test_recovery(self):
        with tempfile.TemporaryDirectory() as td:
            calls=[]
            def send(route,q,cap,token,*args):
                calls.append((route,q,cap,token))
                if len(calls)==2:
                    raise TimeoutError()
                return dict(code='ok',data=dict(item=dict(status='done',text='sample',segments=[])))
            args=['batch','links.txt','--yes','--max-usd','0.36','--out',td+'/run']
            with self.assertRaises(TimeoutError):
                main(args,send)
            main(args+['--resume'],send)
            self.assertEqual(calls[1],calls[2])
            self.assertEqual(len(calls),3)
            self.assertTrue(Path(td+'/run/video-002/transcript.txt').exists())

    @patch.dict(os.environ,ONEFEED_API_KEY='fixture')
    def test_csv(self):
        with tempfile.TemporaryDirectory() as td:
            calls=[]
            def send(route,q,cap,token,*args):
                calls.append(route)
                return dict(code='ok',data=dict(items=[dict(id='1',text='=SUM()')]),page=dict(next_cursor='page2' if len(calls)==1 else None))
            main(['comments','123','--pages','2','--yes','--max-usd','0.04','--out',td+'/run'],send)
            self.assertEqual(len(calls),2)
            self.assertEqual(Path(td+'/run/export.csv').read_text().count("'=SUM()"),1)

    @patch.dict(os.environ,ONEFEED_API_KEY='fixture')
    def test_rate_card(self):
        with tempfile.TemporaryDirectory() as td:
            ids=Path(td)/'ids.txt'
            ids.write_text('123\n123\n')
            calls=[]
            def send(route,q,cap,*args):
                calls.append((route,q,cap))
                return dict(code='ok',data=dict(item=json.loads(Path('cards.json').read_text())['A']))
            args=['rates',str(ids),'--format','30s','--settlement','flat','--budget','6000','--yes','--max-usd','0.04','--out',td+'/run']
            main(args,send)
            main(args+['--resume'],send)
            self.assertEqual(calls,[('douyin/xingtu/creators/rates/get',{'id':'123'},'0.04')])
