"""Verify the pinned tree and Codex package. No installation or network."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

ROOT = Path(__file__).resolve().parent.parent
UP = ROOT / 'upstream/pstack'
DIST = ROOT / 'distribution'
PLUGIN = DIST / 'plugins/pstack'
SOURCE_COMMIT = '8519d086ddfcc39141ee186d63fb30f27e30f4fb'
SNAPSHOT = 'defc4895e1ba72b7192d051a9560ee9d0c6ad363'
SUMS = '93218c518349aa5f322f317e00d1d2e9aba1579e2996e1c4fbb5f158d3f0b2d0'


def ensure(ok, msg):
    if not ok:
        raise ValueError(str(msg))


def digest(kind, data):
    return hashlib.sha1(kind.encode() + b' ' + str(len(data)).encode() + b'\0' + data).digest()


def tree(root):
    items = []
    ensure(root.is_dir() and not root.is_symlink(), root)
    for f in root.iterdir():
        ensure(not f.is_symlink(), f)
        if f.is_dir():
            mode, oid, key = b'40000', tree(f), f.name + '/'
        else:
            ensure(f.is_file(), f)
            mode = b'100755' if f.stat().st_mode & 0o111 else b'100644'
            oid, key = digest('blob', f.read_bytes()), f.name
        items.append((key.encode(), mode + b' ' + f.name.encode() + b'\0' + oid))
    return digest('tree', b''.join(row for _, row in sorted(items)))


def provenance(record=ROOT/'provenance/README.md'):
    text = record.read_text(encoding='utf-8')
    for item in [f'https://github.com/cursor/plugins/tree/{SOURCE_COMMIT}/pstack',
                 f'https://github.com/cursor/plugins/commit/{SOURCE_COMMIT})',
                 '`0.15.51`', 'Lauren Tan', 'MIT', SNAPSHOT, SUMS]:
        ensure(item in text, 'source identity mismatch')
    entry = json.loads((UP/'plugin.json').read_bytes())
    ensure(entry['name']=='pstack' and entry['version']=='0.15.51' and entry['license']=='MIT', 'source metadata')


def original(root=UP):
    provenance()
    sums = (ROOT / 'provenance/SHA256SUMS').read_bytes()
    ensure(hashlib.sha256(sums).hexdigest() == SUMS, 'provenance')
    hashes = {line[73:]: line[:64] for line in sums.decode().splitlines()
              if line[64:73] == '  pstack/'}
    ensure(len(hashes) == 643, 'count')
    ensure(tree(root).hex() == SNAPSHOT, 'snapshot tree or executable bit')
    files = {p.relative_to(root).as_posix(): p for p in root.rglob('*') if p.is_file()}
    ensure(files.keys() == hashes.keys(), 'file set')
    ensure(sum(p.stat().st_size for p in files.values()) == 6598249, 'bytes')
    for path, p in files.items():
        ensure(hashlib.sha256(p.read_bytes()).hexdigest() == hashes[path], path)
    print('T01 643 files / 6,598,249 bytes / tree + modes + SHA-256')


def read(p):
    return p.read_text(encoding='utf-8')


def manifest(root=PLUGIN, foundation=False):
    source = json.loads(read(UP / 'plugin.json'))
    package = json.loads(read(root / 'plugin.json'))
    compat = json.loads(read(root / '.codex-plugin/plugin.json'))
    for key in ('name', 'author', 'license', '$schema'):
        ensure(source[key] == package[key], key)
    ensure(source['name'] == compat['name'] == 'pstack', 'plugin name')
    ensure(package['version'] == compat['version'] == source['version'] + '-codex.1', 'version')
    ensure((root / 'LICENSE').read_bytes() == (UP / 'LICENSE').read_bytes(), 'license')
    market = json.loads(read(root.parents[1] / '.agents/plugins/marketplace.json'))
    entry, = market['plugins']
    ensure(market['name'] == 'pstack-local' and entry['name'] == 'pstack', 'catalog')
    ensure(entry['source'] == dict(source='local', path='./plugins/pstack'), 'source')
    ensure(entry['policy']['installation'] == 'AVAILABLE', 'auto install')
    ensure(set(package) == set(source) and set(compat) == {'name','version','description','skills'}, 'overlay')
    ensure(compat['skills'] == './skills/', 'skill directory')
    base = {p.parent.name: read(p).split('---', 2)[1]
            for p in (UP / 'skills').glob('*/SKILL.md')}
    policies = {p.parents[1].name: read(p) for p in (root / 'skills').glob('*/agents/openai.yaml')}
    ensure(len(base) == 60 and base.keys() == policies.keys(), 'targets')
    explicit = set()
    for name, header in base.items():
        ensure('name: ' + name + '\n' in header, name)
        restricted = '\ndisable-model-invocation: true\n' in header
        if restricted:
            explicit.add(name)
        ensure(policies[name] == 'policy:\n  allow_implicit_invocation: ' +
               str(not restricted).lower() + '\n', name + ' policy')
    ensure(set(base) - explicit == {'setup-pstack'}, 'selection')
    found = {p.parent.name: p for p in (root / 'skills').glob('*/SKILL.md')}
    ensure(found.keys() == ({n for n in base if n.startswith('principle-')} if foundation else base.keys()), 'entries')
    for n, p in found.items():
        header, body = read(p).split('\n---\n', 1)
        prefix = '---\nname: ' + n + '\ndescription: '
        ensure(header.startswith(prefix) and 0 < len(json.loads(header[len(prefix):])) <= 1024, n)
        ensure(body.strip() and p.stat().st_size < 64 * 1024, p)
    print(f'T02/T03 {len(found)} skill bodies, 60 matching policies / 59 explicit / setup eligible')


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--foundation', action='store_true', help='M1 only')
    args = arg.parse_args()
    original()
    manifest(foundation=args.foundation)
    print('distribution tree', tree(DIST).hex())
