import { createHash } from 'node:crypto'
import { constants, copyFileSync, lstatSync, mkdirSync, readFileSync, readdirSync, realpathSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename, dirname, isAbsolute, join, relative, resolve, sep } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = dirname(fileURLToPath(import.meta.url))
const catalog = '.agents/plugins/marketplace.json'
const pluginPath = 'plugins/pstack'
const prefix = pluginPath + '/'
const usage = 'pstack verify [--cache INSTALLED_PATH | --project PROJECT_ROOT] | copy-project PROJECT_ROOT | list | show NAME | --help'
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
  for (const required of ['README.md', 'pstack.mjs', catalog,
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

function inside(parent, child) {
  const rel = relative(parent, child)
  return !isAbsolute(rel) && rel !== '..' && !rel.startsWith('..' + sep)
}

// Only the catalog file and plugin directory belong to pstack. Never replace
// their parents, follow a link into another project, or merge a marketplace.
function project(input, map, files, copy) {
  const target = resolve(input)
  expect(lstatSync(target).isDirectory() && !relative(target, realpathSync(target)),
    'Select an existing project directory without links or junctions.')
  expect(!inside(root, target) && !inside(target, root), 'Keep the project separate from the distribution.')
  const reserved = [homedir(), join(homedir(), '.codex'), join(homedir(), '.agents'), process.env.CODEX_HOME]
  expect(!reserved.some(p => p && !relative(resolve(p), target)), 'Select a project, not a user or Codex home.')
  const parents = ['.agents', '.agents/plugins', 'plugins']
  const absent = []
  for (const sub of [...parents, catalog, pluginPath]) {
    const path = join(target, sub)
    const parent = dirname(path)
    if (!absent.includes(parent)) {
      const name = basename(path)
      expect(!readdirSync(parent).some(n => n !== name && n.toLowerCase() === name),
        'Case conflict at ' + sub)
    }
    const st = lstatSync(path, { throwIfNoEntry: false })
    if (parents.includes(sub)) {
      if (!st && copy) absent.push(path)
      else expect(st?.isDirectory(), 'Missing directory or unsafe link at ' + sub)
    } else if (copy) {
      expect(!st, 'Already exists: ' + sub + '. No overwrite. Use verify --project to check a previous copy.')
    }
  }

  const manifest = join(target, catalog)
  const dest = join(target, pluginPath)
  if (copy) {
    for (const dir of absent) mkdirSync(dir)
    mkdirSync(dest)
    for (const file of files.keys()) {
      const out = join(dest, file)
      mkdirSync(dirname(out), { recursive: true })
      copyFileSync(join(root, pluginPath, file), out, constants.COPYFILE_EXCL)
    }
  }
  // Publish the catalog last, only after the plugin tree passed verification.
  compare(dest, files, false)
  if (copy) copyFileSync(join(root, catalog), manifest, constants.COPYFILE_EXCL)
  const st = lstatSync(manifest)
  expect(st.isFile() && st.nlink === 1 &&
    (process.platform === 'win32' || !(st.mode & 0o111)) &&
    createHash('sha256').update(readFileSync(manifest)).digest('hex') === map.get(catalog),
    'Unexpected marketplace file. Leave the project catalog intact.')
  console.log('pstack | ' + (files.size + 1) + ' project files match' +
    (copy ? ' | copied only, no Codex registration' : ''))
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
  const files = new Map([...map].filter(([f]) => f.startsWith(prefix)).map(([f,h]) => [f.slice(prefix.length),h]))
  if (command === 'copy-project' || (command === 'verify' && args[0] === '--project')) {
    const copy = command === 'copy-project'
    const folder = args[copy ? 0 : 1]
    expect(args.length === (copy ? 1 : 2) && folder.trim() && !folder.startsWith('-'), usage)
    const entry = JSON.parse(readFileSync(join(root, catalog), 'utf8'))
    const [item] = entry.plugins
    expect(entry.name === 'pstack-local' && entry.plugins.length === 1 && item.name === plugin.name &&
      item.source.source === 'local' && item.source.path === './' + pluginPath &&
      item.policy.installation === 'AVAILABLE', 'Unexpected marketplace definition.')
    project(folder, map, files, copy)
  } else if (command === 'verify') {
    expect(!args.length || (args.length === 2 && args[0] === '--cache' && args[1].trim()), usage)
    if (args.length) {
      const target = resolve(args[1])
      const source = join(root, prefix)
      const installed = lstatSync(target, { bigint: true })
      const original = lstatSync(source, { bigint: true })
      const actual = realpathSync(target)
      const projectSource = join(dirname(dirname(actual)), pluginPath)
      expect(installed.isDirectory() && relative(projectSource, actual) && actual !== realpathSync(source) &&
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
