# Creator quotes, batch transcripts and video comments

[Download the five-file kit](https://github.com/onefeedapi/onefeedapi-python/releases/download/research-v0.1.0/research.zip). Unzip it into a new directory and run these examples there with Python 3.9+. No dependencies, API key or network access needed for the examples.

## Can I book a 30-second Douyin placement for CNY 6,000?

    python3 research.py rates cards.json --format 30s --settlement flat --budget 6000

In this fictional shortlist A qualifies at 5,800. C is over budget and D needs a quote. B offers photos only, so it drops out even though it costs less. Match format and settlement labels exactly as they appear on the cards. Save the creator-to-card mapping as JSON, or replace cards.json with a text file of numeric Xingtu creator IDs for a live lookup. Redirect stdout from the offline JSON comparison to save the report. A listed rate does not guarantee availability.

## Which clip contains the sentence I want to quote?

    python3 research.py batch links.txt

The two distinct WeChat Channels links cost at most USD 0.36 under this plan. Query strings and duplicate links are removed before numbering. For live work, replace the illustrative links with public https://weixin.qq.com/sph/ links you may process. Each video gets a numbered directory with transcript.txt and segments.json. Use timestamps to check the original context.

## How many different comments mention shipping?

    python3 research.py comments 14559898883113486609 --pages 2

Use a numeric WeChat Channels video ID. Open export.csv and filter text for shipping terms. Repeated IDs across pages count once. Two people posting the same words still count separately. This samples top-level comments, not all replies.

## Live runs and recovery

[Get a key](https://onefeedapi.com/en/console/) and set ONEFEED_API_KEY privately. Check the offline plan first. For a live two-page comment export append `--out shipping --yes --max-usd 0.04`. Limits per creator, video and comment page are USD 0.04, 0.18 and 0.02 respectively. Creator budget is a separate value in the selected currency. These are client ceilings. A higher price can stop a request. Successful empty pages may cost money. Failed calls are free. Submitted transcriptions can settle even after exit.

Keep each output directory private. Use one process per directory. For interruption, repeat the original command with --resume within 23 hours. Page cursors may expire sooner, so resume within an hour. If a checkpoint is missing or expired, review your billing before starting again.

## 中文说明

下载解压后，在目录中运行以上三行示例即可离线试用。星图按币种、作品形式与结算方式筛选，示例中只有 A 符合 6000 元预算。实查时用每行一个达人数字 ID 的文本文件替换 cards.json。批量转写每行一个公开视频号分享链接，去重后按顺序保存逐字稿与时间戳。评论导出使用视频数字 ID，按评论 ID 去重，导出一级评论 CSV。

实查需设置 ONEFEED_API_KEY，指定新目录并添加 --yes 和 --max-usd 美元上限。达人合作预算与接口费用分开计算。成功空页可能收费，失败不扣费，已提交的转写任务退出后仍可能结算。请勿共享任务目录或并发执行同一任务。中断后用原命令追加 --resume，建议一小时内续取，超过 23 小时先核账。
