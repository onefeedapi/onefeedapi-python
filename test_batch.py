from unittest import TestCase, mock
from pathlib import Path
from tempfile import TemporaryDirectory
import onefeed_batch as b
import csv

class Batch(TestCase):
    def setUp(self):
        d=TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.plan=dict(platforms=list(b.PLATFORMS),query='demo',cap='0.02',comments=1)
        self.client=mock.Mock()
        self.client.call.side_effect=lambda *a,**k: {'data':{'items':[{'id':'1','title':'=X'},{'id':'1'}]}}

    def test_resume(self):
        rows=b.collect(self.root,self.plan,self.client)
        self.assertEqual(len(rows),4)
        self.assertEqual(b.collect(self.root,self.plan,self.client),rows)
        self.assertEqual(self.client.call.call_count,8)
        with self.assertRaises(ValueError):
            b.collect(self.root,dict(self.plan,query='changed'),self.client)

    def test_uncertain(self):
        self.client.call.side_effect=TimeoutError
        with self.assertRaises(TimeoutError): b.collect(self.root,self.plan,self.client)
        with self.assertRaises(RuntimeError): b.collect(self.root,self.plan,self.client)
        self.client.call.assert_called_once()

    def test_ranking(self):
        rows=b.collect(self.root,self.plan,self.client)
        for r,fans in zip(rows,[0,None,100,20000]):
            r['post'].update(author={'followers':fans},metrics={'likes':1000})
        b.reports(rows,self.root,10000,500,0.2)
        with (self.root/'posts.csv').open(encoding='utf-8-sig') as f:
            data=list(csv.DictReader(f))
        self.assertEqual([r['status'] for r in data],['match','other','unknown','unknown'])
        self.assertEqual(data[0]['title'],"'=X")

    @mock.patch('onefeed_batch.collect')
    def test_budget(self,send):
        args=['batch','--query','camera','--out',str(self.root),'--comments','2']
        with mock.patch('sys.argv',args): b.main()
        for budget in ['0.11','-1','NaN']:
            with mock.patch('sys.argv',args+['--yes','--budget',budget]),self.assertRaises(SystemExit): b.main()
        send.assert_not_called()
