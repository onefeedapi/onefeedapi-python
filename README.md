# OneFeedAPI for Python

Clone this repository. Run `python -m unittest` offline. Use Python 3.9+ and install locally with `python -m pip install .`.

```python
from onefeedapi import OneFeedAPI
api = OneFeedAPI()
print([c['id'] for c in api.catalog() if 'xiaohongshu' in c['id']])
```

Paid example with ONEFEED_API_KEY set in your environment:

```python
response = api.call('xiaohongshu.notes.search', {'query': '露营'}, max_price='0.02')
print(response['data'], response.get('page'), response.get('meta', {}).get('billing'))
```

GET endpoints only. Keep identifiers as strings. Reuse idempotency_key only for an identical retry. No automatic retries. APIError includes request_id and billing when provided.

中文：查询目录免费。每次仅取一页，下一页沿用参数加 cursor。空结果或确认计费的异常也可能收费。

[Docs](https://onefeedapi.com/docs/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python) · [中文文档](https://onefeedapi.com/zh/docs/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python) · [Console](https://onefeedapi.com/console/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python)

Contact: support@onefeedapi.com
