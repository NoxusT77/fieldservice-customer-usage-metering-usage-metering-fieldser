import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, error, status):
        self.error = error
        self.status = status
        super().__init__(str(error))


class InfraiAccount:
    """Small account client: envelope decoding happens before status handling."""

    def __init__(self, api_key=None, base_url="https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def _request(self, method, path, body=None, query=None, idempotency_key=None):
        url = f"{self.base_url}{path}"
        if query:
            url += "?" + urlencode(query)
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        payload = None if body is None else json.dumps(body).encode()
        for attempt in range(3):
            try:
                response = urlopen(Request(url, data=payload, headers=headers, method=method), timeout=20)
                status = response.status
                raw = response.read()
            except HTTPError as exc:
                status = exc.code
                raw = exc.read()
            except URLError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
                continue
            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                raise InfraiError(envelope.get("error", {}), status)
            if status == 429 and attempt < 2:
                time.sleep(int(response.headers.get("Retry-After", 2 ** attempt)))
                continue
            if status >= 500 and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            return envelope.get("data")
        raise RuntimeError("request retries exhausted")

    def create_key(self, name, scopes, idempotency_key):
        return self._request("POST", "/v1/account/keys/create", {"name": name, "scopes": scopes, "idempotency_key": idempotency_key}, idempotency_key=idempotency_key)

    def set_budget(self, hard_cap_usd, period, idempotency_key):
        return self._request("PUT", "/v1/account/budget/set", {"hard_cap_usd": hard_cap_usd, "period": period}, idempotency_key=idempotency_key)

    def usage_timeseries(self, customer_id):
        # account.usage.timeseries
        return self._request("GET", "/v1/account/usage/timeseries", query={"customer_id": customer_id})
