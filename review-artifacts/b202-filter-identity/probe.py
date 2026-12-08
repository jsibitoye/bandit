"""Run Bandit's actual B202 CLI against source-only filter fixtures."""
import json
import platform
import subprocess
import sys
from pathlib import Path

cases = {
    'literal_data': 'import tarfile\ntar.extractall(filter="data")\n',
    'canonical_data_filter': 'import tarfile\ntar.extractall(filter=tarfile.data_filter)\n',
    'module_alias_data_filter': 'import tarfile as tf\ntar.extractall(filter=tf.data_filter)\n',
    'direct_import_data_filter': 'import tarfile\nfrom tarfile import data_filter\ntar.extractall(filter=data_filter)\n',
    'renamed_safe_import': 'import tarfile\nfrom tarfile import data_filter as safe_filter\ntar.extractall(filter=safe_filter)\n',
    'local_function_same_name': 'import tarfile\ndef data_filter(member, path):\n    return member\ntar.extractall(filter=data_filter)\n',
    'other_namespace_same_attribute': 'import tarfile\ntar.extractall(filter=custom.data_filter)\n',
    'fully_trusted_renamed': 'import tarfile\nfrom tarfile import fully_trusted_filter as data_filter\ntar.extractall(filter=data_filter)\n',
    'ordinary_custom_filter': 'import tarfile\ntar.extractall(filter=custom_filter)\n',
    'fully_trusted_canonical': 'import tarfile\ntar.extractall(filter=tarfile.fully_trusted_filter)\n',
    'explicit_none': 'import tarfile\ntar.extractall(filter=None)\n',
    'no_filter': 'import tarfile\ntar.extractall()\n',
    'method_members': 'import tarfile\ntar.extractall(members=validator.filter_members(tar))\n',
    'unrelated_helper': 'import tarfile\nmy_extractall()\n',
}

folder = Path(__file__).resolve().parent
(folder / 'fixtures').mkdir(exist_ok=True)
results = []
for name, source in cases.items():
    fixture = folder / 'fixtures' / (name + '.py')
    fixture.write_text(source, encoding='utf-8')
    proc = subprocess.run([sys.executable, '-m', 'bandit', '-q', '-t', 'B202', '-f', 'json', str(fixture)],
                          text=True, encoding='utf-8', capture_output=True)
    report = json.loads(proc.stdout)
    results.append(dict(case=name, source=source, exitCode=proc.returncode,
                        findings=[{key:item[key] for key in ('test_id','issue_severity','issue_confidence','line_number','issue_text')} for item in report['results']],
                        errors=report['errors'], stderr=proc.stderr))
revision = subprocess.run(['git','rev-parse','HEAD'],cwd=sys.argv[1],capture_output=True,text=True,check=True).stdout.strip()
payload = dict(revision=revision,python=platform.python_version(),platform=platform.system(),
               scope='Static source-only scans through the B202 command line. No fixture execution, archives or live targets.',results=results)
(folder / (sys.argv[2] + '-results.json')).write_text(json.dumps(payload,indent=2),encoding='utf-8')
for item in results:
    print(item['case'],item['exitCode'],[finding['issue_severity'] for finding in item['findings']],bool(item['stderr']))
