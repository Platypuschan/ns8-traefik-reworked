"""set-route/20writeconfig contracts with stubbed NS8 helpers; run with python3 -m unittest discover -s tests."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'imageroot/actions/set-route/20writeconfig'

STUBS = {
    'agent.py': 'statuses = []\n\ndef set_status(value):\n    statuses.append(value)\n',
    'cert_helpers.py': 'def update_redis_hosts_key_and_notify_event():\n    pass\n',
    'get_route.py': 'import json, os\n\ndef get_route(data, ignore_error=False):\n    return json.loads(os.environ.get("STUB_ROUTE", "{}"))\n',
}


def run_set_route(request, existing=None, other_configs=None):
    """Run the action in a scratch directory; return (returncode, stdout, stderr, written config)."""
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as stubs:
        for name, text in STUBS.items():
            Path(stubs, name).write_text(text)
        work = Path(tmp)
        (work / 'configs').mkdir()
        for name, config in (other_configs or {}).items():
            (work / 'configs' / name).write_text(yaml.safe_dump(config))
        runner = ('import runpy, sys; sys.path.insert(0, sys.argv[1]); '
                  'runpy.run_path(sys.argv[2], run_name="__main__")')
        env = dict(os.environ, AGENT_ID='module/traefik1', STUB_ROUTE=json.dumps(existing or {}))
        proc = subprocess.run([sys.executable, '-c', runner, stubs, str(SCRIPT)], input=json.dumps(request),
                              text=True, capture_output=True, cwd=work, env=env)
        written = work / 'configs' / f'{request["instance"]}.yml'
        config = yaml.safe_load(written.read_text()) if written.exists() else None
        return proc.returncode, proc.stdout, proc.stderr, config


class RemovedClientCertificateTests(unittest.TestCase):
    """The client_certificates option was removed again: routes never carry TLS client options."""
    base = {'instance': 'app1', 'url': 'http://127.0.0.1:2000', 'host': 'app.example.org', 'http2https': True}

    def test_plain_route_has_no_client_certificate_configuration(self):
        code, _, err, config = run_set_route(self.base)
        self.assertEqual(code, 0, err)
        self.assertNotIn('options', config['http']['routers']['app1-https']['tls'])
        self.assertNotIn('tls', config)

    def test_route_api_no_longer_knows_the_option(self):
        for name in ('imageroot/actions/set-route/validate-input.json', 'imageroot/actions/get-route/validate-output.json',
                     'imageroot/actions/set-route/20writeconfig', 'imageroot/actions/set-route/29waitsync',
                     'imageroot/pypkg/get_route.py', 'README.md'):
            self.assertNotIn('client_certificates', (ROOT / name).read_text(), name)
        self.assertFalse((ROOT / 'tests/15_client_certificates.robot').exists())


if __name__ == '__main__':
    unittest.main()
