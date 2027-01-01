import hashlib
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile


class WindowsBundle(unittest.TestCase):
    def test_offline_build_checks_the_runtime_before_replacing_the_bundle(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("docs", "windows", "familytime"):
                shutil.copytree(source / directory, root / directory)
            shutil.copyfile(source / "make-client.sh", root / "make-client.sh")
            (root / ".env").write_text("FT_LAN_IP=192.0.2.1\n")
            manifest = root / "windows/runtime.sha256"
            _, filename = manifest.read_text().split()
            cache = root / ".runtime-cache" / filename
            cache.parent.mkdir()
            runtime = b"test runtime"
            cache.write_bytes(runtime)
            manifest.write_text(f"{hashlib.sha256(runtime).hexdigest()}  {filename}\n")
            build = ["bash", "make-client.sh"]
            subprocess.run(build, cwd=root, check=True, capture_output=True)
            bundle = root / "windows-client.zip"
            with ZipFile(bundle) as z:
                self.assertEqual(z.read("windows/" + filename), runtime)
                self.assertEqual(z.read("windows/runtime.sha256"), manifest.read_bytes())
                self.assertEqual(z.read("windows/server-url.txt"), b"http://192.0.2.1:8443")
                self.assertIn("windows/Install.ps1", z.namelist())
                self.assertIn("familytime/agent.py", z.namelist())
            original = bundle.read_bytes()
            cache.write_bytes(b"corrupted")
            result = subprocess.run(build, cwd=root, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"checksum mismatch", result.stderr)
            self.assertEqual(bundle.read_bytes(), original)
