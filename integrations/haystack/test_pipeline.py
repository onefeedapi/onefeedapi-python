import unittest
from unittest.mock import patch
from onefeedapi import OneFeedAPI
from pipeline import build, InMemoryDocumentStore, SocialSearchDocuments

XHS = "xiaohongshu.notes.search"
WX = "wechat.posts.search"


@patch("socket.socket.connect", side_effect=AssertionError("network disabled"))
class Tests(unittest.TestCase):
    def test_pipeline(self, _):
        store = InMemoryDocumentStore()
        self.addCleanup(store.shutdown)
        pipe = build(store)
        page = {"data":{"items":[{"id":"A","title":"Same"},{"id":"A","title":"Same"},
                                  {"id":"B","title":"Same"}]}}
        for source, expected in [(XHS,2),(XHS,0),(WX,2)]:
            result = pipe.run({"convert":{"page":page,"capability":source}})
            self.assertEqual(result["write"]["documents_written"],expected)
        self.assertEqual(store.count_documents(),4)

    def test_filter(self, _):
        page = {"data":{"items":[None,{},{"note_id":42,"text":"你好","token":"hidden"},
                                 {"id":"42","title":"again"}]},"page":{"next_cursor":7}}
        result = SocialSearchDocuments().run(page,XHS)
        self.assertEqual(result["skipped"],3)
        self.assertEqual(result["next_cursor"],"7")
        self.assertEqual(result["documents"][0].meta,{"source":XHS,"source_id":"42"})

    def test_errors(self, _):
        for page in [{},{"data":{"items":{}}},{"code":"error","data":{"items":[]}}]:
            with self.assertRaises(ValueError):
                SocialSearchDocuments().run(page,WX)
        self.assertEqual(SocialSearchDocuments().run({"data":{"items":[]}},WX)["documents"],[])

    def test_sdk_request(self, _):
        client = OneFeedAPI("offline-example")
        with patch("onefeedapi._get",return_value={"data":{"items":[]}}) as transport:
            with self.assertRaises(ValueError):
                client.call(XHS,{"query":"tea"},max_price="0")
            transport.assert_not_called()
            page = client.call(XHS,{"query":"tea"},max_price="0.02")
            request = transport.call_args.args[0]
            self.assertEqual(request.full_url,"https://onefeedapi.com/v1/xiaohongshu/notes/search?query=tea")
            self.assertEqual(request.get_header("X-max-price"),"0.02")
            self.assertEqual(request.get_header("Authorization"),"Bearer offline-example")
            self.assertEqual(SocialSearchDocuments().run(page,XHS)["documents"],[])
