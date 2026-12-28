# Python 社媒数据 SDK、跨平台播放量监测和小红书搜索

[Select an agent skill by task · 按任务安装技能](https://github.com/onefeedapi/skills/blob/main/FIELD-GUIDE.md)

[达人报价筛选、视频号批量转写与评论导出](exporters/RESEARCH.md) · Python 3.9+

**Install one exporter from PyPI** · [RedNote comments](https://pypi.org/project/onefeedapi-rednote-comments/) · [Douyin comments](https://pypi.org/project/onefeedapi-douyin-comments/) · [Bilibili comments](https://pypi.org/project/onefeedapi-bilibili-comments/) · [WeChat Channels transcript](https://pypi.org/project/onefeedapi-channels-transcript/) · [WeChat articles](https://pypi.org/project/onefeedapi-wechat-articles/)

```sh
python3 -m pip install onefeedapi-rednote-comments
onefeedapi-rednote-comments 0123456789abcdef01234567 --pages 2
```

This prints a two-page cost ceiling offline. To export a CSV, use your own public note ID and follow the [live and recovery instructions](exporters/README.md#onefeedapi-social-data-exporters).

[English](README.en.md) · [OneFeedAPI](README.md)

## [批量监测抖音、TikTok、YouTube 和 Instagram 播放量变化](examples/workflow/README.zh-CN.md)

一份投放清单可以同时放四个平台。每条记录填写 `platform` 和字符串 `id`。抖音和 TikTok 用数字作品编号，YouTube 用 11 位视频编号，Instagram 用链接里的帖子短码。可填上次的 `previous_views`。同平台同编号只读一次，基准取第一条。

```sh
python3 examples/workflow/runner.py
```

先处理当前页的笔记编号与标题，再检查是否还有下一页。只有继续翻页时才传回游标。保持关键词和排序不变，记录已经用过的游标，防止重复请求。

## 示例与结果核对

在仓库根目录运行。
```sh
python3 -m unittest test_sdk
```
以下代码可单独运行。第二页沿用查询条件，游标已经出现过就停止。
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

## 相关接口与参数

- [小红书笔记搜索](https://onefeedapi.com/zh/apis/xiaohongshu/notes/search/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=reference_zh)

仅使用已授权的公开数据。样例中的记录是虚构的。实时请求可能计费，翻页前请查看单次费用并设置预算。

[免费注册并领取试用额度](https://onefeedapi.com/console/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=guide_zh&capability=xiaohongshu.notes.search) · [查看定价](https://onefeedapi.com/zh/pricing/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=guide_zh)

## [两份话题样本重复了多少？](https://github.com/onefeedapi/creator-desk/blob/main/hashtag-overlap/SKILL.md)

用字符串保存作品 ID。两组分别为 01、02 和 02、03 时，共有 1 条，合并去重后 3 条，第二组只新增 03。请先对齐时间窗。

```sh
npx skills add onefeedapi/creator-desk --skill hashtag-overlap
```

[Export comments, WeChat article reads and timed transcripts · 评论、公众号阅读数与视频号转写工具](exporters/README.md)
