"""build-images.sh: a local build never silently differs from a released one (T3). buildah is a recording stand-in."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIGEST = 'ghcr.io/o/rt@sha256:' + 'a' * 64


class BuildImages(unittest.TestCase):
    def build(self, **env):
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
        (tmp / 'bin').mkdir(); (tmp / 'imageroot').mkdir(); (tmp / 'ui').mkdir()
        (tmp / 'bin/buildah').write_text('#!/bin/bash\necho "$*" >> "%s/calls"\n[[ $1 == from ]] && echo c\nexit 0\n' % tmp); (tmp / 'bin/buildah').chmod(0o755)
        r = subprocess.run(['bash', str(ROOT / 'build-images.sh')], cwd=tmp, capture_output=True, text=True,
                           env=dict(PATH=f'{tmp}/bin:{os.environ["PATH"]}', **env))
        calls = (tmp / 'calls').read_text() if (tmp / 'calls').exists() else ''
        return r, calls

    def test_without_a_runtime_choice_nothing_is_built(self):
        r, calls = self.build()
        self.assertEqual(r.returncode, 2); self.assertNotIn('commit', calls)

    def test_runtime_must_be_a_digest(self):
        for bad in ('docker.io/traefik:v3', 'x@sha256:abc', ''):
            r, calls = self.build(RUNTIME_IMAGE=bad, LOCAL_UPSTREAM_RUNTIME='')
            self.assertEqual(r.returncode, 2, bad); self.assertNotIn('commit', calls)

    def test_the_published_runtime_is_referenced_unmarked(self):
        r, calls = self.build(RUNTIME_IMAGE=DIGEST)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f'org.nethserver.images={DIGEST}', calls); self.assertNotIn('build-runtime', calls)

    def test_upstream_runtime_needs_an_explicit_request_and_is_labelled(self):
        r, calls = self.build(LOCAL_UPSTREAM_RUNTIME='1')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('org.nethserver.ns8.build-runtime=local-upstream-runtime', calls)
        self.assertIn('WARNING', r.stderr)


if __name__ == '__main__':
    unittest.main()
