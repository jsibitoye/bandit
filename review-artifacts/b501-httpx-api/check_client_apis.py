"""Exercise local client argument handling with recording transports only."""
import asyncio
import importlib.metadata
import json
import platform
from pathlib import Path

import httpx
import requests

records = []
transport_calls = []


def transport(request):
    transport_calls.append(str(request.url))
    return httpx.Response(200)


def check_sync():
    for method in ("get", "post"):
        for verify in (False, True):
            with httpx.Client(transport=httpx.MockTransport(transport)) as client:
                try:
                    getattr(client, method)("https://example.invalid/", verify=verify)
                except TypeError as exc:
                    records.append({"client": "httpx.Client", "method": method,
                                    "verify": verify, "error": str(exc)})
                else:
                    raise AssertionError("Unexpected per-request verify support")
    for verify in (False, True):
        with httpx.Client(verify=verify, transport=httpx.MockTransport(transport)) as client:
            assert client.get("https://example.invalid/").status_code == 200
            records.append({"client": "httpx.Client", "constructor_verify": verify,
                            "status": 200})


async def check_async():
    for method in ("get", "post"):
        for verify in (False, True):
            async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as client:
                try:
                    await getattr(client, method)("https://example.invalid/", verify=verify)
                except TypeError as exc:
                    records.append({"client": "httpx.AsyncClient", "method": method,
                                    "verify": verify, "error": str(exc)})
                else:
                    raise AssertionError("Unexpected per-request verify support")
    for verify in (False, True):
        async with httpx.AsyncClient(verify=verify, transport=httpx.MockTransport(transport)) as client:
            assert (await client.get("https://example.invalid/")).status_code == 200
            records.append({"client": "httpx.AsyncClient", "constructor_verify": verify,
                            "status": 200})


class RecordingAdapter(requests.adapters.BaseAdapter):
    def send(self, request, **kwargs):
        self.verify = kwargs["verify"]
        response = requests.Response()
        response.status_code = 200
        response.request = request
        return response

    def close(self):
        pass


def check_requests():
    for method in ("get", "post"):
        for verify in (False, True):
            with requests.Session() as session:
                session.trust_env = False
                adapter = RecordingAdapter()
                session.mount("https://", adapter)
                response = getattr(session, method)("https://example.invalid/", verify=verify)
                assert response.status_code == 200 and adapter.verify is verify
                records.append({"client": "requests.Session", "method": method,
                                "verify": verify, "adapter_verify": adapter.verify,
                                "status": response.status_code})


check_sync()
asyncio.run(check_async())
check_requests()
assert len(transport_calls) == 4
result = {"python": platform.python_version(),
          "versions": {p: importlib.metadata.version(p) for p in ("requests", "httpx")},
          "cases": records, "case_count": len(records),
          "httpx_transport_calls": len(transport_calls),
          "network": "No sockets or real requests: MockTransport and recording adapter only.",
          "limitation": "Checks API argument handling, not a live TLS handshake."}
Path(__file__).with_name("client-api-results.json").write_text(json.dumps(result, indent=2))
print(json.dumps(result))
