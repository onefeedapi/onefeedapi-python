# Python 社媒数据 SDK、跨平台播放量监测和小红书搜索 · Python SDK for video view tracking and RedNote search

Install with `python -m pip install -U onefeedapi` (Python 3.9+).

## Find small creators with unusually strong engagement · 低粉高赞筛选

```sh
onefeed-batch --demo --out stove
onefeed-batch --saved stove/records.json --max-followers 3000 --min-likes 600 --ratio 0.3 --out review
```

A stove clip with 720 likes and 1,500 followers scores 0.48. A post with 1,200 likes but no follower count stays **unknown**. The ratio is a shortlist signal, not a view rate. Check the publication date before comparing clips. The demo and re-ranking use local files only.

## Search four networks and sample comments · 跨平台搜索和评论导出

```sh
onefeed-batch --query "camp stove" --platforms douyin,rednote,tiktok,youtube --comments 2 --cap 0.02 --out study
```

This command only estimates the ceiling. Four search pages plus one comments page for each of the first two distinct post IDs per platform means at most 12 requests, capped at USD 0.24 in this example. A cap is not a quote. For a paid run set ONEFEED_API_KEY locally and append `--budget 0.24 --yes`. A route above the cap can fail. Successful empty pages may be billed. No profile calls are made.

每个平台只搜索第一页。按平台和作品编号连接 posts.csv 与 comments.csv，空白代表未采样，0 代表采样后没有评论。粉丝数或点赞数缺失时标为 unknown。保留 records.json 便于重新筛选。使用相同账号、参数和目录可续取已保存的结果。若存在未确认请求，先核对账单，不要直接删除 pending 文件重试。不要并发使用同一目录，不要公开结果或凭据。

Keep the output private. Repeat the same command in the same directory with the same account to reuse completed pages. An uncertain request blocks automatic replay. Check usage before making a fresh run. Only process public data you are authorized to use.

[Search parameters](https://onefeedapi.com/apis/douyin/videos/search/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=batch) · [Review prices](https://onefeedapi.com/pricing/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=batch)

[Index saved RedNote and WeChat results in Haystack · 将已保存的搜索结果导入 Haystack](https://github.com/onefeedapi/onefeedapi-python/tree/main/integrations/haystack/)

[Select an agent skill by task · 按任务安装技能](https://github.com/onefeedapi/skills/blob/main/FIELD-GUIDE.md)

[达人报价筛选、视频号批量转写与评论导出](https://github.com/onefeedapi/onefeedapi-python/blob/main/exporters/RESEARCH.md) · Python 3.9+

**Install one exporter from PyPI** · [RedNote comments](https://pypi.org/project/onefeedapi-rednote-comments/) · [Douyin comments](https://pypi.org/project/onefeedapi-douyin-comments/) · [Bilibili comments](https://pypi.org/project/onefeedapi-bilibili-comments/) · [WeChat Channels transcript](https://pypi.org/project/onefeedapi-channels-transcript/) · [WeChat articles](https://pypi.org/project/onefeedapi-wechat-articles/)

```sh
python3 -m pip install onefeedapi-rednote-comments
onefeedapi-rednote-comments 0123456789abcdef01234567 --pages 2
```

This prints a two-page cost ceiling offline. To export a CSV, use your own public note ID and follow the [live and recovery instructions](https://github.com/onefeedapi/onefeedapi-python/tree/main/exporters/README.md#onefeedapi-social-data-exporters).

OneFeedAPI 提供小红书笔记搜索、抖音热榜和微信公众号文章查询等 多个平台的接口。可先查看[实时价格](https://onefeedapi.com/zh/pricing/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python)，再决定是否调用。请求失败不扣费。成功返回空列表可能计费，批量任务按成功子请求结算。

Search RedNote notes, check Douyin trends or retrieve WeChat articles across the supported platforms. Check [live prices](https://onefeedapi.com/pricing/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python) before making a request. Failed requests are free. Successful empty pages can cost credits. Batch jobs charge only for successful components.

[中文教程](https://github.com/onefeedapi/onefeedapi-python/blob/main/README.zh-CN.md) · [English guide](https://github.com/onefeedapi/onefeedapi-python/blob/main/README.en.md)

[免费注册并领取试用额度](https://onefeedapi.com/console/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=readme_zh&capability=xiaohongshu.notes.search) · [查看定价](https://onefeedapi.com/zh/pricing/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=readme_zh) · [Sign up for trial credit](https://onefeedapi.com/en/console/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=readme_en&capability=xiaohongshu.notes.search) · [Pricing](https://onefeedapi.com/pricing/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=readme_en)

## [批量监测抖音、TikTok、YouTube 和 Instagram 播放量变化](https://github.com/onefeedapi/onefeedapi-python/blob/main/examples/workflow/README.zh-CN.md)

[Track view changes across Douyin, TikTok, YouTube and Instagram](https://github.com/onefeedapi/onefeedapi-python/blob/main/examples/workflow/README.md) · [CSV](https://github.com/onefeedapi/onefeedapi-python/tree/main/examples/workflow/expected.csv)

离线示例，无需密钥。Run offline with Python 3.9+.

```sh
python3 examples/workflow/runner.py
```

先处理当前页的笔记编号与标题，再检查是否还有下一页。只有继续翻页时才传回游标。保持关键词和排序不变，记录已经用过的游标，防止重复请求。

Read note IDs and titles from the current page before inspecting pagination. Keep the query and sort order fixed, and stop when a cursor repeats. Every additional page needs its own budget.

| 中文接口文档 | API reference |
|---|---|
| [小红书笔记搜索](https://onefeedapi.com/zh/apis/xiaohongshu/notes/search/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=reference_zh) | [Xiaohongshu note search](https://onefeedapi.com/apis/xiaohongshu/notes/search/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=reference_en) |

[Python SDK on PyPI](https://pypi.org/project/onefeedapi/) · Python 3.9+

```sh
python -m pip install onefeedapi
```

List Xiaohongshu endpoints without an API key. Save the example as `catalog_demo.py` and run `python catalog_demo.py`.

首次运行只读取接口目录。返回的小红书接口 ID 可用于下一步查看参数和定价。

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

For local development, clone this repository and run `python -m unittest` offline.

GET endpoints only. Keep identifiers as strings. Reuse idempotency_key only for an identical retry. No automatic retries. APIError includes request_id and billing when provided.

中文：查询目录免费。每次仅取一页，下一页沿用参数加 cursor。失败请求不扣费，成功返回空列表可能计费。

[Docs](https://onefeedapi.com/docs/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python) · [中文文档](https://onefeedapi.com/zh/docs/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python) · [Pricing](https://onefeedapi.com/pricing/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python)

Contact: support@onefeedapi.com

**[Python 保存分页进度](https://onefeedapi.com/zh/guides/xiaohongshu-api-python/?utm_source=pypi&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=field_note)**

保存下一页游标时同时记录原关键词和排序。换关键词后从第一页开始，避免把旧查询的游标带到新任务里。

Store the query alongside the cursor and reset both when changing topics.

## [两份话题样本重复了多少？ · Measure overlap across two hashtag exports](https://github.com/onefeedapi/creator-desk/blob/main/hashtag-overlap/SKILL.md)

用字符串保存作品 ID。两组分别为 01、02 和 02、03 时，共有 1 条，合并去重后 3 条，第二组只新增 03。请先对齐时间窗。

Keep video IDs as strings. With [“01”, “02”] and [“02”, “03”] from the same period, one of three unique videos overlaps. Only “03” expands the sample.

```sh
npx skills add onefeedapi/creator-desk --skill hashtag-overlap
```

[Export comments, WeChat article reads and timed transcripts · 评论、公众号阅读数与视频号转写工具](https://github.com/onefeedapi/onefeedapi-python/blob/main/exporters/README.md)
