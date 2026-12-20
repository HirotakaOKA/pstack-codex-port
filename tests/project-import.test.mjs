// Run with node --test tests/project-import.test.mjs. No Codex profile or network is needed.
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { existsSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, readdirSync,
  realpathSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import test from 'node:test'

const dist = resolve(import.meta.dirname, '../distribution')
const catalog = '.agents/plugins/marketplace.json'
const plugin = 'plugins/pstack'
const expected = readFileSync(join(dist, 'SHA256SUMS'), 'utf8').trimEnd().split('\n')
  .map(line => line.slice(66)).filter(p => p === catalog || p.startsWith(plugin + '/')).sort()

function put(root, name, body) {
  const file = join(root, name)
  mkdirSync(dirname(file), { recursive: true })
  writeFileSync(file, body)
}

function paths(root) {
  return readdirSync(root, { recursive: true }).map(s => s.replaceAll('\\', '/')).sort()
}

function fixture(t) {
  const dir = mkdtempSync(join(realpathSync(tmpdir()), 'pstack 取り込み '))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const project = join(dir, '既存 project')
  const home = join(dir, 'home')
  const config = join(dir, 'codex home')
  for (const path of [project, home, config]) mkdirSync(path)
  function run(status, ...args) {
    const result = spawnSync(process.execPath, [join(dist, 'pstack.mjs'), ...args], {
      cwd: dir, encoding: 'utf8', timeout: 15000,
      env: { ...process.env, HOME: home, USERPROFILE: home, CODEX_HOME: config }
    })
    assert.ifError(result.error)
    assert.equal(result.status, status, args.join(' ') + '\n' + result.stderr + result.stdout)
    return result.stdout
  }
  return { dir, project, home, config, run }
}

test('copy only the local catalog and complete plugin, preserving existing project files', t => {
  const { project, home, config, run } = fixture(t)
  const previous = ['AGENTS.md', '.codex/config.toml', '.codex/agents/custom.toml',
    '.agents/skills/example/SKILL.md', '.agents/plugins/local.txt', 'plugins/other/settings']
  for (const name of previous) put(project, name, 'keep ' + name)
  assert.equal(expected.length, 251)
  assert.match(run(0, 'copy-project', project), /251 project files match/)
  assert.match(run(0, 'verify', '--project', project), /251 project files match/)
  run(2, 'copy-project', project)
  run(2, 'verify', '--cache', join(project, plugin))
  const files = paths(project).filter(p => lstatSync(join(project, p)).isFile())
  assert.deepEqual(files, [...expected, ...previous].sort())
  for (const name of expected)
    assert.deepEqual(readFileSync(join(project, name)), readFileSync(join(dist, name)), name)
  for (const name of previous)
    assert.equal(readFileSync(join(project, name), 'utf8'), 'keep ' + name)
  assert.deepEqual(paths(home), [])
  assert.deepEqual(paths(config), [])
})

test('stop before either destination changes on pre-existing entries and case collisions', t => {
  const { project, run } = fixture(t)
  for (const [i, name] of [catalog, plugin + '/mine', 'Plugins/pstack/mine',
    '.agents/plugins/Marketplace.json', '.agents', 'plugins'].entries()) {
    const dest = join(project, String(i))
    put(dest, name, 'custom')
    const before = paths(dest)
    run(2, 'copy-project', dest)
    assert.deepEqual(paths(dest), before)
    assert.equal(readFileSync(join(dest, name), 'utf8'), 'custom')
  }
})

test('reject missing, global, overlapping and linked targets without following links', t => {
  const { dir, project, home, config, run } = fixture(t)
  run(2, 'copy-project')
  run(2, 'copy-project', project, 'extra')
  run(2, 'verify', '--project')
  run(2, 'copy-project', join(dir, 'missing'))
  run(2, 'copy-project', home)
  run(2, 'copy-project', config)
  run(2, 'verify', '--project', dist)
  const link = join(project, '.agents')
  symlinkSync(home, link, process.platform === 'win32' ? 'junction' : 'dir')
  run(2, 'copy-project', project)
  assert.ok(!existsSync(join(project, 'plugins')))
  assert.deepEqual(paths(home), [])
  assert.deepEqual(paths(config), [])
})

test('project verification detects changed, missing or extra files without repairing them', t => {
  const { project, run } = fixture(t)
  run(0, 'copy-project', project)
  run(0, 'verify', '--project', project)
  for (const name of [catalog, plugin + '/.codex-plugin/plugin.json', plugin + '/LICENSE']) {
    put(project, name, 'changed')
    run(2, 'verify', '--project', project)
    assert.equal(readFileSync(join(project, name), 'utf8'), 'changed')
    rmSync(join(project, name))
    run(2, 'verify', '--project', project)
    put(project, name, readFileSync(join(dist, name)))
  }
  run(0, 'verify', '--project', project)
  put(project, plugin + '/unexpected', 'keep')
  run(2, 'verify', '--project', project)
})
