import { createHash } from 'node:crypto'
import { lstatSync, readFileSync, readdirSync, realpathSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = dirname(fileURLToPath(import.meta.url))
const prefix = 'plugins/pstack/'
const usage = 'pstack verify [--cache INSTALLED_PATH] | list | show NAME | --help'
const [command = '--help', ...args] = process.argv.slice(2)
const safeName = /^[a-z0-9-]+$/
function expect(ok, reason) {
  if (!ok) throw new Error(reason)
}

function inventory() {
  const file = join(root, 'SHA256SUMS')
  const info = lstatSync(file)
  expect(info.isFile() && info.nlink === 1, 'Expected a regular unshared checksum file.')
  const map = new Map()
  const rows = readFileSync(file, 'utf8').split('\n')
  expect(rows.pop() === '', 'Incomplete checksums.')
  for (const line of rows) {
    const m = /^([a-f0-9]{64})  ([.a-zA-Z0-9_+/-]+)$/.exec(line)
    expect(m && m[2].split('/').every(x => x && !['.', '..', '.git'].includes(x)), 'Invalid checksum entry.')
    expect(m[2] !== 'SHA256SUMS' && !map.has(m[2]), 'Duplicate checksum entry.')
    map.set(m[2], m[1])
  }
  for (const required of ['README.md', 'pstack.mjs', '.agents/plugins/marketplace.json',
    prefix + 'plugin.json', prefix + '.codex-plugin/plugin.json', prefix + 'LICENSE'])
    expect(map.has(required), 'Missing checksum for ' + required)
  return map
}

function compare(folder, expected, source) {
  const unseen = new Set(expected.keys())
  function visit(rel) {
    const here = join(folder, rel)
    expect(lstatSync(here).isDirectory(), 'Expected a local directory.')
    for (const name of readdirSync(here)) {
      if (source && !rel && (name === '.git' || name === 'SHA256SUMS')) continue
      const part = rel + name
      const target = join(folder, part)
      const st = lstatSync(target)
      if (st.isDirectory()) {
        expect([...unseen].some(f => f.startsWith(part + '/')), 'Unexpected directory.')
        visit(part + '/')
        continue
      }
      expect(st.isFile() && st.nlink === 1 && unseen.delete(part), 'Unexpected file or link.')
      const hash = createHash('sha256').update(readFileSync(target)).digest('hex')
      expect(expected.get(part) === hash, 'Checksum mismatch for ' + part)
      if (process.platform !== 'win32') {
        const executable = /(?:\.sh|\/statechart|\/watch-pr)$/.test(part)
        expect(Boolean(st.mode & 0o100) === executable && (executable || !(st.mode & 0o111)),
          'Unexpected execute permission on ' + part)
      }
    }
  }
  visit('')
  expect(!unseen.size, 'Missing ' + unseen.values().next().value)
}

function inspect() {
  const map = inventory()
  compare(root, map, true)
  const plugin = JSON.parse(readFileSync(join(root, prefix, 'plugin.json'), 'utf8'))
  const compat = JSON.parse(readFileSync(join(root, prefix, '.codex-plugin/plugin.json'), 'utf8'))
  expect(compat.name === plugin.name && compat.version === plugin.version && compat.skills === './skills/',
    'Conflicting plugin metadata.')
  const names = [...map.keys()].filter(f => f.startsWith(prefix + 'skills/') && f.endsWith('/SKILL.md'))
    .map(f => f.slice((prefix + 'skills/').length, -'/SKILL.md'.length)).sort()
  expect(plugin.name === 'pstack' && plugin.version === '0.15.51-codex.1' &&
    names.length === 60 && names.every(n => safeName.test(n) && map.has(prefix + 'skills/' + n + '/agents/openai.yaml')),
    'Unexpected pstack version or skill inventory.')
  if (command === 'verify') {
    expect(!args.length || (args.length === 2 && args[0] === '--cache' && args[1].trim()), usage)
    if (args.length) {
      const files = new Map([...map].filter(([f]) => f.startsWith(prefix)).map(([f,h]) => [f.slice(prefix.length),h]))
      const target = resolve(args[1])
      const source = join(root, prefix)
      const installed = lstatSync(target, { bigint: true })
      const original = lstatSync(source, { bigint: true })
      expect(installed.isDirectory() && realpathSync(target) !== realpathSync(source) &&
        (installed.dev !== original.dev || installed.ino !== original.ino),
        'Use the separate installedPath returned by Codex, not the source directory.')
      compare(target, files, false)
    }
    console.log('pstack ' + plugin.version + ' | ' + names.length + ' skills | ' + map.size +
      ' source checksums OK' + (args.length ? ' | cache files match' : ''))
  } else if (command === 'list' && !args.length) {
    for (const name of names) console.log('$pstack:' + name)
  } else if (command === 'show' && args.length === 1 && names.includes(args[0])) {
    process.stdout.write(readFileSync(join(root, prefix, 'skills', args[0], 'SKILL.md')))
  } else throw new Error(usage)
}

try {
  if (['--help', '-h'].includes(command) && !args.length) console.log(usage)
  else inspect()
} catch (err) {
  console.error('pstack:', err.code || err.message)
  process.exitCode = 2
}
