# OneFeedAPI social data exporters

[达人报价筛选、视频号批量转写与评论导出](RESEARCH.md) · Python 3.9+

**Install one exporter from PyPI** · [RedNote comments](https://pypi.org/project/onefeedapi-rednote-comments/) · [Douyin comments](https://pypi.org/project/onefeedapi-douyin-comments/) · [Bilibili comments](https://pypi.org/project/onefeedapi-bilibili-comments/) · [WeChat Channels transcript](https://pypi.org/project/onefeedapi-channels-transcript/) · [WeChat articles](https://pypi.org/project/onefeedapi-wechat-articles/)

```sh
python3 -m pip install onefeedapi-rednote-comments
onefeedapi-rednote-comments 0123456789abcdef01234567 --pages 2
```

This prints a two-page cost ceiling offline. To export a CSV, use your own public note ID and follow the [live and recovery instructions](README.md#onefeedapi-social-data-exporters).

Download the matching wheel from [the verified release](https://github.com/onefeedapi/onefeedapi-python/releases/tag/exporters-v0.1.0). Install that file with `python -m pip install ./filename.whl` on Python 3.9 or newer. No runtime dependencies. Every example below is an offline preview. Use public data you have permission to process.

| Command | Input and output | Documentation |
|---|---|---|
| `onefeedapi-rednote-comments 0123456789abcdef01234567` | RedNote (Xiaohongshu) comments to CSV. Compare buyer questions. Two identical comments from different IDs stay separate. Use a note ID or shared URL. The cap allows higher-priced compatible routes. 小红书一级评论按 ID 去重，保留不同用户的同文提问。可传笔记链接或 ID。 | [Fields](https://onefeedapi.com/apis/xiaohongshu/notes/comments/list/?utm_source=github&utm_medium=referral&utm_campaign=py-rednote-comments) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=py-rednote-comments) · [Get an API key](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=referral&utm_campaign=py-rednote-comments) |
| `onefeedapi-douyin-comments 1234567890123456789` | Douyin video comments to CSV. Review purchase intent by video ID or link. Import IDs as text in spreadsheets. The number of rows sampled is not the total number of comments on a video. 按抖音视频 ID 或链接导出评论，表格请按文本导入长 ID。抽样行数不代表视频评论总数。 | [Fields](https://onefeedapi.com/apis/douyin/videos/comments/list/?utm_source=github&utm_medium=referral&utm_campaign=py-douyin-comments) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=py-douyin-comments) · [Get an API key](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=referral&utm_campaign=py-douyin-comments) |
| `onefeedapi-bilibili-comments BV1ECeJ65EZS` | Bilibili BV comments to CSV. Use the BV number from the watch page. Order reflects the default ranking. For moderation review keep the publication time alongside the comment, since ranking can change between pages. 使用 B 站 BV 号。默认排序可能随时间变化，建议保留发布时间核对。 | [Fields](https://onefeedapi.com/apis/bilibili/videos/comments/list/?utm_source=github&utm_medium=referral&utm_campaign=py-bilibili-comments) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=py-bilibili-comments) · [Get an API key](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=referral&utm_campaign=py-bilibili-comments) |
| `onefeedapi-channels-transcript https://weixin.qq.com/sph/EXAMPLE` | WeChat Channels transcripts and timed segments. Submit a public link once. The cap covers the duration check and transcription. Processing jobs settle automatically even if you close the terminal. Resume promptly with the same arguments to retrieve transcript.txt and segments.json in seconds. 视频号公开链接只提交一次，预算包含时长查询与转写。关闭终端仍会自动结算。续取可导出全文和秒级时间段。 | [Fields](https://onefeedapi.com/apis/wechat_channels/videos/transcript/get/?utm_source=github&utm_medium=referral&utm_campaign=py-channels-transcript) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=py-channels-transcript) · [Get an API key](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=referral&utm_campaign=py-channels-transcript) |
| `onefeedapi-wechat-articles gh_example --reads 3` | WeChat Official Account article history and read counts. Use the original account ID. By default only the article index is fetched. --reads 3 allows up to three additional lookups at $0.02 each for eligible long links. A lower_bound value means at least that many reads. A blank value is unknown. 传公众号原始 ID。默认只导出历史文章。--reads 3 最多另查三篇长链接的阅读数，每篇上限 $0.02。lower_bound 表示下限，空白不是零。 | [Fields](https://onefeedapi.com/apis/wechat_mp/accounts/articles/list/?utm_source=github&utm_medium=referral&utm_campaign=py-wechat-articles) · [Pricing](https://onefeedapi.com/pricing/?utm_source=github&utm_medium=referral&utm_campaign=py-wechat-articles) · [Get an API key](https://onefeedapi.com/en/console/?utm_source=github&utm_medium=referral&utm_campaign=py-wechat-articles) |

For comments and articles, `--pages 2` requests at most two pages. Supply a new directory with `--out sample`. Check the maximum USD cost before setting ONEFEED_API_KEY locally and adding `--yes`. A successful empty page may be charged. Failed calls are free. The preview is a fixed safety cap, not a live quote. A higher price stops the request. Live requests send a fixed tool label alongside normal API headers.

Resume an interrupted run with the original options plus `--resume --yes`. Cursors can expire within an hour. Do not run the same job concurrently. Checkpoints expire locally after 23 hours. Keep private.json confidential. Each tool stores results locally. For example, a row with views=100000 and views_quality=lower_bound means at least 100,000 reads. A missing value should stay blank.

先预览最高费用，确认后才加 `--yes`。评论和文章默认只查一页。中断后保持原命令、目录与密钥不变，追加 `--resume`，不要同时启动多个副本。转写任务即使关闭终端也会自动结算。不要公开工作目录。

Run offline tests from this folder with `python -m unittest`. Build with `python build_tools.py` using setuptools and wheel.
