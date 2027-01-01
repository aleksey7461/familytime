#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

ip=next(line.split('=',1)[1] for line in Path('.env').read_text().splitlines() if line.startswith('FT_LAN_IP='))
manifest = Path('windows/runtime.sha256')
digest, filename = manifest.read_text().split()
version = filename.split('-')[1]
url = f'https://www.python.org/ftp/python/{version}/{filename}'
cache = Path('.runtime-cache') / filename
if cache.exists():
    runtime = cache.read_bytes()
else:
    print(f'Downloading Windows runtime from {url}', flush=True)
    with urlopen(url, timeout=60) as response:
        runtime = response.read()
if sha256(runtime).hexdigest() != digest:
    raise SystemExit(f'Windows runtime checksum mismatch. Replace {cache} with a verified copy from {url}.')
if not cache.exists():
    cache.parent.mkdir(exist_ok=True)
    cache.write_bytes(runtime)

# Replace the previous installer only after the new archive is complete.
with NamedTemporaryFile(dir='.', delete=False) as tmp:
    with ZipFile(tmp,'w',ZIP_DEFLATED) as z:
        for pattern in ('familytime/*.py','windows/*.ps1','windows/*.py','windows/*.cs','windows/*.cmd'):
            for p in sorted(Path('.').glob(pattern)):
                z.write(p)
        z.write(manifest)
        z.writestr('windows/'+filename,runtime,compress_type=ZIP_STORED)
        z.writestr('windows/server-url.txt',f'http://{ip}:8443')
        z.write('docs/WINDOWS.md','README-WINDOWS.md')
Path(tmp.name).replace('windows-client.zip')
print('Windows installer bundle: windows-client.zip')
PY
