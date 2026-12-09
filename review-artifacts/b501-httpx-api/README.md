# B501 client API checks

These checks review PyCQA/bandit PR1411 at 548e0222368da5196b58fb92205b29815a1e9b15 against base f1bd90499efe94d35e88b18d5ce7542daaab0351.

On Python3.11.9, HTTPX0.29.0 rejects per-request verify arguments on Client/AsyncClient get/post. Both False and True raise TypeError before the MockTransport is reached. Its constructor accepts verify, and the unchanged Bandit base already flags Client(verify=False) and AsyncClient(verify=False). Requests2.34.2 Session get/post accepts verify and passes the value to the recording adapter.

Run check_client_apis.py in an environment with httpx==0.29.0 and requests==2.34.2. It exercises16 cases and writes client-api-results.json. Transport handling is local only; these are API compatibility checks, not live TLS-handshake tests.

Run check_b501.py using an interpreter with Bandit and its normal dependencies installed, passing a source checkout and a label:

    python check_b501.py /path/to/bandit-head head
    python check_b501.py /path/to/bandit-base base

Each run invokes the actual B501 CLI on ten isolated snippets, with PYTHONPATH selecting that checkout. The source snippets are scanned, never executed. The output records the exact Git revision, finding IDs, confidence, line numbers and CLI status. The supplied result files omit local checkout paths.

The existing test_requests_ssl_verify_disabled functional test passes on the reviewed head. The review adds API-level validation that the static fixture test does not perform. Other PR findings about import aliases, unrelated functions and chained-call display were already raised by another reviewer and are not claimed as discoveries here.

No Bandit production files were changed for this review.
