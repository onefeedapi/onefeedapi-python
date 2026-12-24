# 批量监测抖音、TikTok、YouTube 和 Instagram 播放量变化

一份投放清单可以同时放四个平台。每条记录填写 `platform` 和字符串 `id`。抖音和 TikTok 用数字作品编号，YouTube 用 11 位视频编号，Instagram 用链接里的帖子短码。可填上次的 `previous_views`。同平台同编号只读一次，基准取第一条。

检查结果中的抖音 +50、TikTok −2 和 Instagram 空值。平台可能修正历史计数，负数要保留，未公开播放量不能按零处理。每个作品上限 $0.002。任务完成后，把输出的 `next-input.json` 用作下一轮输入，换新的运行名和预算。中途恢复则保持原名和原输入。按同一作品比较，不跨平台推算独立观众。

[douyin/videos/metrics](https://onefeedapi.com/zh/apis/douyin/videos/metrics/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots) · [tiktok/videos/get](https://onefeedapi.com/zh/apis/tiktok/videos/get/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots) · [youtube/videos/get](https://onefeedapi.com/zh/apis/youtube/videos/get/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots) · [instagram/posts/get](https://onefeedapi.com/zh/apis/instagram/posts/get/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots)

## 先离线跑一次

在仓库根目录执行，Python 3.9 以上，无第三方依赖。首条命令只跑一步，第二条接着跑。

```sh
cd examples/workflow
python3 runner.py --steps 1
python3 runner.py
python3 -m unittest -q
```

对照 [模拟响应](responses.json) 和 [预期 CSV](expected.csv)。全部为虚构样例，不含客户数据。离线模式即使设置了密钥也不联网。

`~/.onefeedapi-examples/video-snapshots/demo/results.csv`

## 需要真实数据时

以下操作会产生费用。把 [输入样例](input.json) 复制到个人目录的 `my-input.json`，替换成自己的参数。在环境变量 `ONEFEED_API_KEY` 中设置密钥。

```sh
python3 runner.py --live --input "$HOME/my-input.json" --budget 0.008 --run review01
```

同名运行累计按上限分配美元预算，不代表实扣。失败请求不扣费，成功返回空列表可能计费。预算用完后，沿用运行名、输入文件和密钥，提高总预算即可继续。结果和私有进度保存在上面的目录中，子目录名换成运行名。不要分享 state.json。网络中断后用原命令恢复，未确认的请求沿用幂等键，超过 23 小时停止，请先核对账单。
