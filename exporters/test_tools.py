from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from build_tools import TOOLS
from runner import run


class Tools(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        env = patch.dict('os.environ', ONEFEED_API_KEY='fixture')
        env.start()
        self.addCleanup(env.stop)

    def invoke(self, name, send, extra=(), live=True):
        route, cap, _, example, *_ = TOOLS[name]
        args = [example,'--out',str(self.root/name),*extra]
        return run(('py-'+name,route,cap),args+(['--yes'] if live else []),send,lambda _:None)

    def test_preview(self):
        for name in TOOLS:
            self.invoke(name,lambda *_:self.fail(),live=False)
        self.assertFalse(list(self.root.iterdir()))

    def test_comments(self):
        for name in list(TOOLS)[:3]:
            calls = []
            def page(route,q,cap,token,key,source):
                calls.append((q,token))
                self.assertEqual(source,'py-'+name)
                self.assertEqual((route,cap),TOOLS[name][:2])
                if len(calls)==2:
                    raise TimeoutError()
                return dict(code='ok',data=dict(items=[dict(id='003',text='=1+1')]),page=dict(next_cursor='next'))
            with self.assertRaises(TimeoutError):
                self.invoke(name,page,['--pages','3'])
            self.invoke(name,page,['--pages','3','--resume'])
            self.assertEqual(calls[1],calls[2])
            self.assertEqual(calls[2][0]['cursor'],'next')
            self.assertEqual(len(calls),3)
            self.assertEqual((self.root/name/'export.csv').read_text().count("'=1+1"),1)

    def test_transcript(self):
        calls=[]
        def poll(route,q,cap,token,*_):
            calls.append((q,token))
            item = dict(status='processing',job='job1',retry_after_seconds=4) if len(calls)==1 else dict(status='done',text='你好',segments=[dict(start=0,end=1)])
            return dict(code='ok',data=dict(item=item))
        name='channels-transcript'
        self.invoke(name,poll)
        self.invoke(name,poll,['--resume'])
        self.assertEqual(len(calls),2)
        self.assertEqual(calls[1][0],{'job':'job1'})
        self.assertNotEqual(calls[1][1],calls[0][1])
        self.assertEqual((self.root/name/'transcript.txt').read_text(),'你好')

    def test_reads(self):
        calls=[]
        def article(route,q,cap,*_):
            calls.append(route)
            url='https://mp.weixin.qq.com/s?__biz=x&mid=1&idx=1&sn=y'
            if len(calls)==1:
                return dict(code='ok',data=dict(items=[{},dict(url=url),dict(url=url)]),page=dict(next_cursor=None))
            return dict(code='ok',data=dict(item=dict(metrics=dict(views=100000),approximate=[dict(field='metrics.views',kind='lower_bound')])))
        name='wechat-articles'
        self.invoke(name,article,['--reads','1'])
        self.assertEqual(len(calls),2)
        self.assertIn('lower_bound',(self.root/name/'export.csv').read_text())
