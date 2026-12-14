"""OneFeedAPI client. Each call fetches at most one page."""
import json
import os
import re
from urllib.parse import urlencode
from urllib.request import Request, HTTPRedirectHandler, build_opener
from urllib.error import HTTPError

_ORIGIN = 'https://onefeedapi.com'


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class APIError(Exception):
    def __init__(self, status, body):
        super().__init__(f'OneFeedAPI HTTP {status}')
        self.status = status
        self.code = body.get('code')
        self.request_id = body.get('request_id')
        self.billing = (body.get('meta') or {}).get('billing')


def _get(request):
    try:
        with build_opener(_NoRedirect()).open(request, timeout=150) as response:
            return json.load(response)
    except HTTPError as error:
        try:
            body = json.load(error)
        except ValueError:
            body = {}
        raise APIError(error.code, body) from None


class OneFeedAPI:
    def __init__(self, key=None):
        self._key = key or os.environ.get('ONEFEED_API_KEY')

    def catalog(self):
        return _get(Request(_ORIGIN + '/v1/catalog'))['data']['capabilities']

    def call(self, capability, params, *, max_price, idempotency_key=None):
        if not self._key:
            raise ValueError('Set ONEFEED_API_KEY')
        if not re.fullmatch(r'[a-z][a-z0-9_]*(\.[a-z0-9_]+)+', capability) or capability.startswith('admin.'):
            raise ValueError('Invalid capability')
        if not re.fullmatch(r'(0|[1-9]\d*)(\.\d{1,6})?', max_price) or float(max_price) <= 0:
            raise ValueError('Set a positive max_price in USD')
        if any(k.lower() in ('authorization', 'token', 'api_key', 'key') or not isinstance(v, (int, float, str)) for k, v in params.items()):
            raise ValueError('Use scalar public parameters only')
        headers = {'Authorization': 'Bearer ' + self._key, 'X-Max-Price': max_price}
        if idempotency_key:
            headers['Idempotency-Key'] = idempotency_key
        query = urlencode({k: str(v).lower() if isinstance(v, bool) else v for k, v in params.items()})
        url = _ORIGIN + '/v1/' + capability.replace('.', '/') + '?' + query
        return _get(Request(url, headers=headers))
