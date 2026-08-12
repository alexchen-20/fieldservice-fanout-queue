"""Small Infrai queue client for the field-service example."""
import json
import os
import time
import urllib.error
import urllib.request

BASE_URL = "https://api.infrai.cc"

def _request(path, payload=None, method="POST"):
    key = os.environ["INFRAI_API_KEY"]
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    for attempt in range(4):
        request = urllib.request.Request(f"{BASE_URL}{path}", data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 3:
                raise RuntimeError(f"HTTP {error.code}") from error
            retry_after = error.headers.get("Retry-After")
            time.sleep(float(retry_after) if retry_after else 2 ** attempt)
            continue
        if not result.get("ok"):
            raise RuntimeError(str(result.get("error") or "Infrai request failed"))
        return result.get("data") or {}
    raise RuntimeError("Infrai request did not complete")

class _Queue:
    def publish(self, queue, payload):
        return _request("/v1/queue/publish", {"queue": queue, "payload": payload}, "POST")
    def consume(self, queue, max_messages, visibility_timeout):
        return _request("/v1/queue/consume", {"queue": queue, "max_messages": max_messages, "visibility_timeout": visibility_timeout}, "POST")
    def ack(self, queue, message_id):
        return _request("/v1/queue/ack", {"queue": queue, "message_id": message_id}, "POST")

class _Infrai:
    queue = _Queue()

infrai = _Infrai()
