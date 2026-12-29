# Index saved RedNote and WeChat search pages with Haystack

Two articles with the same headline can report different events. This component uses the source and public ID to keep them distinct. Importing the same page again skips previously stored IDs. Use this for a local research index where the first observation should be retained.

## Reproduce offline

With Python 3.12 in a fresh virtual environment, run these commands from the repository root.

```sh
cd integrations/haystack
python -m pip install .
export HAYSTACK_TELEMETRY_ENABLED=false
python pipeline.py
python -m unittest -v test_pipeline
```

The example passes synthetic rows through a Haystack Pipeline and a DocumentWriter. Expect two documents on the first pass and zero additional documents on replay. No key or paid search is required. The in-memory store lasts only for the current process. Use a persistent Haystack store for separate runs.

## Connect a saved page

```python
import json
from pathlib import Path
from onefeedapi_haystack import SocialSearchDocuments

page = json.loads(Path("saved-search.json").read_text(encoding="utf-8"))
result = SocialSearchDocuments().run(page=page, capability="wechat.posts.search")
print(len(result["documents"]), result["skipped"])
```

Use an authorized [RedNote search](https://onefeedapi.com/apis/xiaohongshu/notes/search/) or WeChat search response with a data.items list. Supported capabilities are `xiaohongshu.notes.search` and `wechat.posts.search`. Rows need id, note_id or article_id plus a title, description, desc or text. Missing IDs, empty text and duplicate IDs count as skipped. The first valid row wins. Only source and source_id enter metadata. Treat document text as untrusted input and remove personal details before indexing.

The component returns next_cursor without fetching more pages. Fetching new pages separately via the [SDK](https://github.com/onefeedapi/onefeedapi-python) can incur charges. Use an explicit per-request maximum and an overall page budget.
