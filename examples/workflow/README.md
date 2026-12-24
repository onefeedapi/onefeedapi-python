# Track view changes across Douyin, TikTok, YouTube and Instagram

Each row takes a platform, a string ID and optional `previous_views`. Use numeric IDs for Douyin and TikTok, an eleven-character YouTube ID and the shortcode for Instagram. The first baseline wins for duplicate platform/ID pairs.

Check the +50 Douyin delta, −2 TikTok correction and blank Instagram count. Missing metrics stay blank. View definitions differ across platforms. Each lookup is capped at $0.002. After completion, supply `next-input.json` to a new named run with its own budget to measure the next interval. To resume this interval keep the original name and input.

[douyin/videos/metrics](https://onefeedapi.com/apis/douyin/videos/metrics/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots) · [tiktok/videos/get](https://onefeedapi.com/apis/tiktok/videos/get/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots) · [youtube/videos/get](https://onefeedapi.com/apis/youtube/videos/get/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots) · [instagram/posts/get](https://onefeedapi.com/apis/instagram/posts/get/?utm_source=github&utm_medium=referral&utm_campaign=onefeedapi-python&utm_content=video-snapshots)

## Reproduce a stop and restart

Run from the repository root with Python 3.9+ and the standard library. The first command stops after one step. The second resumes it.

```sh
cd examples/workflow
python3 runner.py --steps 1
python3 runner.py
python3 -m unittest -q
```

Compare the [synthetic responses](responses.json) and [expected CSV](expected.csv). No customer data is included. Local mode never sends requests, even if a key is set.

`~/.onefeedapi-examples/video-snapshots/demo/results.csv`

## Optional paid use

Copy [input.json](input.json) to `my-input.json` in your home folder. Replace the sample values and supply the key through the environment variable `ONEFEED_API_KEY`.

```sh
python3 runner.py --live --input "$HOME/my-input.json" --budget 0.008 --run review01
```

The budget is a cumulative USD ceiling for this run, not the invoice. Successful empty pages may use credits. Failed requests are free. Increase the total with the same run name, input and key to continue. Replace demo in the output path with your run name. Keep state.json private. Resume after interruption with the identical command. Unconfirmed requests reuse the same idempotency key for up to 23 hours. Reconcile older requests before proceeding.
