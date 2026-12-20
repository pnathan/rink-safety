"""Run from a checkout. Archives are reconstructed in a new directory."""
import hashlib, pathlib, zipfile, shutil, sys
root = pathlib.Path(__file__).resolve().parent
dst = pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'restored').resolve()
dst.mkdir(parents=True,exist_ok=False)
def check(path,digest):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError('Integrity failure for '+str(path))
path = dst/'Helmet-research.zip'
with path.open('wb') as out:
    for i in range(18):
        with (root/f'archives/Helmet-research.zip.{i:03}').open('rb') as chunk:
            shutil.copyfileobj(chunk,out)
check(path,'17e3f28ca9bef713db52df9c5905d49de94baab61871ada1b049325bcaa17042')
audit=root/'archives/Validation.zip'
check(audit,'df7f2bd6d0572abec4e6f0cc610503d465c5cd4c63a2fa1312a7f4b91948f0ae')
with zipfile.ZipFile(path) as z:z.extractall(dst)
for line in (dst/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    check(dst/name,digest)
with zipfile.ZipFile(audit) as z:z.extractall(dst/'validation')
print('Verified archives and all files in SHA256SUMS. See',dst/'START.md')
