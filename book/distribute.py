"""Build and check a public source tree, PDF, ZIP and static site from one revision."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT):
    subprocess.run(args, cwd=cwd, check=True)


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    if not os.getenv('COURSEBOOK_REVISION'):
        os.environ['COURSEBOOK_REVISION'] = subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    src, site = out/'source', out/'site'
    if (ROOT/'doc/slides').is_dir():
        run(sys.executable, 'book/package.py', '--release-source', out/'source.zip')
        with ZipFile(out/'source.zip') as z:
            z.extractall(src)
        (src/'MAIN_REVISION').write_text(os.environ['COURSEBOOK_REVISION']+'\n', encoding='ascii')
    else:
        src = ROOT
        os.environ['COURSEBOOK_REVISION'] = (ROOT/'MAIN_REVISION').read_text().strip()
    if (src/'doc').exists():
        raise ValueError('Unexpected mirror in public source')
    run('node', 'book/build.cjs', cwd=src)
    pdf = out/'CS2680-coursebook-zh.pdf'
    archive = out/'CS2680-coursebook-offline.zip'
    run('node', 'book/print.cjs', pdf, cwd=src)
    run(sys.executable, 'book/package.py', '--pdf', pdf, archive, cwd=src)
    with ZipFile(archive) as z:
        z.extractall(site)
    (site/'.nojekyll').touch()
    if (site/pdf.name).read_bytes() != pdf.read_bytes():
        raise ValueError('PDF mismatch')
    for test in ('test_routes', 'test_system'):
        run(sys.executable, 'book/tests/'+test+'.py', site, cwd=src)
    run('node', 'book/tests/test_reading.cjs', site, cwd=src)
    for test in ('test_studio', 'test_practice'):
        run(sys.executable, 'book/tests/'+test+'.py', cwd=src)
    files = [pdf, archive]
    (out/'SHA256SUMS.txt').write_bytes(''.join(
        hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n' for f in files).encode())


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve())
