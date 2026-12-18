// Read the delivered files as data. A syntax and reference check does not replace execution.
import test from 'node:test'
import assert from 'node:assert/strict'
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { isBuiltin, stripTypeScriptTypes } from 'node:module'
import { spawnSync } from 'node:child_process'
import path from 'node:path'

const root = path.resolve(import.meta.dirname, '../../distribution')
const files = readdirSync(root, { recursive: true }).map(f => f.replaceAll('\\','/'))
const read = f => readFileSync(path.join(root, f), 'utf8')

test('Read every shipped script, check syntax and all literal module references without evaluating modules', () => {
  const scripts = files.filter(f => /\.(?:ts|mjs)$/.test(f))
  assert.equal(scripts.length, 62)
  assert.equal(scripts.filter(f=>f.endsWith('.ts')).length,53)
  const processes = [], dynamic = []
  let edges=0
  for (const file of scripts) {
    const source=read(file)
    const js=file.endsWith('.ts') ? stripTypeScriptTypes(source, { mode: 'strip' }) : source
    const checked=spawnSync(process.execPath,['--input-type=module','--check'],{input:js,encoding:'utf8',timeout:5000})
    assert.equal(checked.status,0,file+' '+checked.stderr)
    for (const [,target] of source.matchAll(/(?:from\s*|import\(\s*|require\(\s*|^import\s+)["']([^"']+)["']/gm)) {
      if (isBuiltin(target)) {
        if (target==='node:child_process') processes.push(file)
        assert.doesNotMatch(target,/^node:(?:http|https|http2|net|tls|dgram|dns)$/)
        continue
      }
      assert.ok(target.startsWith('.'), file+' '+target)
      const resolved=path.resolve(root,path.dirname(file),target)
      assert.ok(resolved.startsWith(root+path.sep) && statSync(resolved).isFile(), file+' '+target)
      edges++
    }
    if (/import\s*\(\s*[^'"\s]/.test(source)) dynamic.push(file)
    assert.doesNotMatch(source,/\b(?:eval|fetch|WebSocket)\s*\(/)
  }
  assert.equal(edges,112)
  const skills='plugins/pstack/skills/'
  assert.deepEqual(dynamic,[skills+'statechart/scripts/worker.ts'])
  assert.match(read(dynamic[0]),/process\.env\.PSTACK_VIEW !== path\.resolve\(moduleFile\)/)
  assert.deepEqual(processes.sort(),['poteto-mode/scripts/watch-pr/github.ts','poteto-mode/scripts/worktree-audit.mjs',
    'statechart/scripts/kill.ts','statechart/scripts/lean/run.ts','statechart/scripts/run.ts','statechart/scripts/statechart.ts']
    .map(f=>skills+f).sort())
  for (const file of files.filter(f=>f.endsWith('/package.json')))
    assert.deepEqual(JSON.parse(read(file)),{private:true,type:'module'})
})

test('Windows and Linux launchers point at the same eight Node entries', () => {
  const cmd=files.filter(file=>file.endsWith('.cmd'))
  assert.equal(cmd.length,8)
  assert.equal(files.filter(file=>file.endsWith('.ps1')).length,cmd.length)
  for (const file of cmd) {
    const stem=file.slice(0,-4)
    const basename=path.basename(stem)
    const extra=['statechart','watch-pr'].includes(basename)
    const target=(extra?'main':basename)+'.mjs'
    const sh=read(stem+(extra?'':'.sh')), ps=read(stem+'.ps1'), batch=read(file)
    assert.ok(files.includes(path.posix.join(path.posix.dirname(file),target)))
    assert.ok(batch.includes('"%~dp0'+target+'" %*') && batch.includes('setlocal DisableDelayedExpansion'))
    assert.ok(ps.includes('(Join-Path $PSScriptRoot "'+target+'") @args') && ps.includes('exit $LASTEXITCODE'))
    assert.ok(sh.includes('exec node "$root/'+target+'" "$@"'))
    for (const source of [sh,ps,batch]) assert.match(source,/127/)
  }
})
