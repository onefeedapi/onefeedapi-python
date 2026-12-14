import unittest
from unittest.mock import patch
from onefeedapi import OneFeedAPI

class TestClient(unittest.TestCase):
    @patch('onefeedapi._get')
    def test_search(self, get):
        api = OneFeedAPI('fake')
        with self.assertRaises(ValueError):
            api.call('x.posts.search', {}, max_price='0')
        get.assert_not_called()
        get.return_value = {'data':{'items':[]}}
        result = api.call('x.posts.search', {'query':'a&b'}, max_price='0.04')
        self.assertEqual(result['data']['items'], [])
        get.assert_called_once()
        req = get.call_args.args[0]
        self.assertEqual(req.full_url,'https://onefeedapi.com/v1/x/posts/search?query=a%26b')
        self.assertEqual(req.get_header('X-max-price'),'0.04')
        self.assertEqual(req.get_header('Authorization'),'Bearer fake')
