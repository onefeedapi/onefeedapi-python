# Python SDK for video view tracking and RedNote search

[Select an agent skill by task · 按任务安装技能](https://github.com/onefeedapi/skills/blob/main/FIELD-GUIDE.md)

[Compare Douyin creator rates, transcribe a batch or export Channels comments](exporters/RESEARCH.md) · Python 3.9+

**Install one exporter from PyPI** · [RedNote comments](https://pypi.org/project/onefeedapi-rednote-comments/) · [Douyin comments](https://pypi.org/project/onefeedapi-douyin-comments/) · [Bilibili comments](https://pypi.org/project/onefeedapi-bilibili-comments/) · [WeChat Channels transcript](https://pypi.org/project/onefeedapi-channels-transcript/) · [WeChat articles](https://pypi.org/project/onefeedapi-wechat-articles/)

```sh
python3 -m pip install onefeedapi-rednote-comments
onefeedapi-rednote-comments 0123456789abcdef01234567 --pages 2
```

This prints a two-page cost ceiling offline. To export a CSV, use your own public note ID and follow the [live and recovery instructions](exporters/README.md#onefeedapi-social-data-exporters).

[简体中文](README.zh-CN.md) · [OneFeedAPI](README.md)

## [Track view changes across Douyin, TikTok, YouTube and Instagram](examples/workflow/README.md)

Each row takes a platform, a string ID and optional `previous_views`. Use numeric IDs for Douyin and TikTok, an eleven-character YouTube ID and the shortcode for Instagram. The first baseline wins for duplicate platform/ID pairs.

```sh
python3 examples/workflow/runner.py
```

Read note IDs and titles from the current page before inspecting pagination. Keep the query and sort order fixed, and stop when a cursor repeats. Every additional page needs its own budget.

## Try the example and check the result

Run from the repository root.
```sh
python3 -m unittest test_sdk
```
Run this standalone example. Reuse the query for page two and reject any cursor you have seen before.
```python
page = {"code":"ok","data":{"items":[{"id":"n1","title":"雪地徒步"}]},
        "page":{"has_more":True,"next_cursor":"example-2"}}
seen = set()
if page.get("code") != "ok" or not isinstance(page.get("data",{}).get("items"), list):
    raise ValueError("Check request ID and billing receipt")
for note in page["data"]["items"]:
    print(note["id"], note.get("title"))
cursor = page["page"].get("next_cursor")
if page["page"].get("has_more") and cursor and cursor not in seen:
    seen.add(cursor)
    print({"query":"雪地徒步","cursor":cursor})
```

## Endpoint reference

- [Xiaohongshu note search](https://onefeedapi.com/apis/xiaohongshu/notes/search/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=reference_en)

Use only public data you are authorized to process. Sample records are fictional. Live calls may incur charges. Review the price and set a budget before requesting another page.

[Sign up for trial credit](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=guide_en&capability=xiaohongshu.notes.search) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=guide_en)

## [Measure overlap across two hashtag exports](https://github.com/onefeedapi/creator-desk/blob/main/hashtag-overlap/SKILL.md)

Keep video IDs as strings. With [“01”, “02”] and [“02”, “03”] from the same period, one of three unique videos overlaps. Only “03” expands the sample.

```sh
npx skills add onefeedapi/creator-desk --skill hashtag-overlap
```

[Export comments, WeChat article reads and timed transcripts · 评论、公众号阅读数与视频号转写工具](exporters/README.md)
