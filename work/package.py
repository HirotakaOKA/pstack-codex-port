"""Verify the exact reviewed product tree. Never publish or install."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

from check import DIST, ROOT, UP, ensure, read, tree, manifest

LIST = ROOT/'work/files.txt'
SUMS = 'SHA256SUMS'


def approved(source=LIST):
    result = {}
    distinct = set()
    for line in read(source).splitlines():
        match = re.fullmatch(r'(100644|100755)  ([a-zA-Z0-9_+./-]+)',line)
        ensure(match, 'invalid inventory entry')
        mode, key = match.groups()
        parts = key.lower().split('/')
        ensure(all(x and not x.endswith('.') for x in parts),key)
        ensure(not set(parts).intersection({
            'work','upstream','distribution','provenance','tests','test','.git',
            'node_modules','__pycache__','.github','.codex','.env','hooks','hooks.json',
            '.mcp.json','mcp.json','config.toml','agents.md'}),key)
        for item in parts:
            ensure(not re.match(r'^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)',item),key)
        ensure(key.lower() not in distinct, 'case or path collision')
        distinct.add(key.lower())
        result[key] = int(mode,8)
    ensure(list(result) == sorted(result) and SUMS in result, 'sort or checksums entry')
    return result


def validate(root=DIST, refresh=False):
    approved_files = approved()
    ensure(root.is_dir() and not root.is_symlink(), 'invalid product root')
    files = {}
    dirs = {q.as_posix() for f in approved_files for q in Path(f).parents}
    for p in root.rglob('*'):
        key = p.relative_to(root).as_posix()
        st = p.lstat()
        if stat.S_ISDIR(st.st_mode):
            ensure(key in dirs, 'unexpected folder ' + key)
            continue
        ensure(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'unexpected link or type ' + key)
        ensure(key in approved_files, 'unexpected file ' + key)
        if os.name != 'nt':
            ensure((st.st_mode & 0o111) == (approved_files[key] & 0o111), 'wrong executable bit ' + key)
        files[key] = p
    missing = set(approved_files) - set(files)
    ensure(not missing or (refresh and missing == {SUMS}), 'missing files ' + str(sorted(missing)))
    plugin = root/'plugins/pstack'
    manifest(plugin)
    for src in (UP/'skills').glob('*/references/**/*'):
        if src.is_file():
            ensure((plugin/src.relative_to(UP)).is_file(), 'lost reference '+src.name)
    for src in (UP/'docs/guide').rglob('*'):
        if src.is_file():
            dest = root/src.relative_to(UP)
            ensure(dest.is_file(),dest)
            if src.suffix == '.jpg':
                ensure(src.read_bytes() == dest.read_bytes(),dest)
    for f in (plugin/'skills').glob('*/SKILL.md'):
        ensure(f.stat().st_size <= 7600, 'entry truncation risk '+f.parent.name)
    for key in files:
        if key.endswith('.md'):
            for token in ['codex-work/', 'phase0-staging/', '/workspace/scratch/', 'work/plans.md']:
                ensure(token not in read(files[key]), 'work reference '+key)
    sums = ''.join(hashlib.sha256(files[key].read_bytes()).hexdigest()+'  '+key+'\n'
                   for key in approved_files if key != SUMS).encode('utf-8')
    if refresh:
        with tempfile.NamedTemporaryFile(dir=root,delete=False) as out:
            out.write(sums)
            tmp = Path(out.name)
        tmp.chmod(0o644)
        tmp.replace(root/SUMS)
    ensure((root/SUMS).read_bytes() == sums, 'digest inventory differs')
    return tree(root).hex()


def export(folder):
    expected = validate()
    folder.mkdir()
    for key in approved():
        dest = folder/key
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(DIST/key,dest)
    ensure(validate(folder) == expected, 'copy mismatch')
    return expected


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group()
    group.add_argument('--write-sums', action='store_true', help='After review, refresh hashes for approved paths only.')
    group.add_argument('--export', type=Path,help='Create a fresh product-only directory.')
    args = ap.parse_args()
    sha = export(args.export) if args.export else validate(refresh=args.write_sums)
    print(len(approved()), 'reviewed files including SHA256SUMS | Git tree',sha)
