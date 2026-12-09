"""Run the actual B501 CLI on isolated snippets for the selected checkout."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

checkout = Path(sys.argv[1]).resolve()
label = sys.argv[2]
cases = {
    "requests_get_false": "import requests\nsession = requests.Session()\nsession.get('https://example.invalid/', verify=False)\n",
    "requests_post_false": "import requests\nsession = requests.Session()\nsession.post('https://example.invalid/', verify=False)\n",
    "requests_get_true": "import requests\nsession = requests.Session()\nsession.get('https://example.invalid/', verify=True)\n",
    "httpx_get_false": "import httpx\nclient = httpx.Client(timeout=30)\nclient.get('https://example.invalid/', verify=False)\n",
    "httpx_post_false": "import httpx\nclient = httpx.Client(timeout=30)\nclient.post('https://example.invalid/', verify=False)\n",
    "httpx_get_true": "import httpx\nclient = httpx.Client(timeout=30)\nclient.get('https://example.invalid/', verify=True)\n",
    "httpx_async_get_false": "import httpx\nclient = httpx.AsyncClient()\nasync def run():\n    await client.get('https://example.invalid/', verify=False)\n",
    "httpx_constructor_false": "import httpx\nclient = httpx.Client(verify=False)\nclient.get('https://example.invalid/')\n",
    "httpx_async_constructor_false": "import httpx\nclient = httpx.AsyncClient(verify=False)\nasync def run():\n    await client.get('https://example.invalid/')\n",
    "httpx_constructor_true": "import httpx\nclient = httpx.Client(verify=True)\nclient.get('https://example.invalid/')\n",
}
env = dict(os.environ, PYTHONPATH=str(checkout), PYTHONIOENCODING="utf-8")
rows = []
with tempfile.TemporaryDirectory(prefix="b501-api-") as directory:
    for name, source in cases.items():
        path = Path(directory) / (name + ".py")
        path.write_text(source)
        proc = subprocess.run([sys.executable, "-m", "bandit", "-q", "-t", "B501", "-f", "json", str(path)],
                              cwd=checkout, env=env, capture_output=True)
        assert proc.returncode in (0, 1), proc.stderr.decode()
        report = json.loads(proc.stdout)
        assert not report["errors"], report["errors"]
        findings = [{k: issue[k] for k in ("test_id", "issue_severity", "issue_confidence", "line_number", "issue_text")}
                    for issue in report["results"]]
        rows.append({"case": name, "source": source, "exit_code": proc.returncode, "findings": findings})
head = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "HEAD"]).decode().strip()
result = {"head": head, "cases": rows}
Path(__file__).with_name("b501-" + label + "-results.json").write_text(json.dumps(result, indent=2))
print(json.dumps(result))
