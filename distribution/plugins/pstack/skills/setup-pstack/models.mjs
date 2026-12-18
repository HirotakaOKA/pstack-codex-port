// Pure projection of pstack's nine model preferences. Never query a provider or edit a profile.
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const levels = ['low', 'medium', 'high', 'xhigh']
const costs = new Map([['large', 0], ['medium', 1], ['small', 2]])
const aliases = new Set(['inherit-parent', 'auto'])
const opus = 'claude-opus-5-5-xhigh-fast'
const worker = 'claude-opus-5-5-high-fast'
const fable = 'claude-fable-5-2-high'
const gemini = 'gemini-4-neon-xhigh'
const defaults = {
  'feature, refactoring': [opus], 'bug-fix': [opus], 'perf-issue': [opus],
  hillclimb: [opus], 'judgment and prose': [opus],
  'arena runners': [fable, worker, gemini], 'arena cross-judge pool': [worker, gemini],
  'swarm workers': [worker], 'interrogate reviewers': [fable, worker, gemini]
}
const token = /^[A-Za-z0-9][A-Za-z0-9._:+/-]{0,159}$/
function check(ok, what) {
  if (!ok) throw new Error('Invalid ' + what)
}
const isToken = value => typeof value === 'string' && token.test(value)
function record(value, what) {
  check(value !== null && typeof value === 'object' && !Array.isArray(value), what)
  return value
}

function family(id) {
  const key = id.replace(/^cursor-/, '')
  if (key.startsWith('claude-fable-')) return 'claude-fable'
  if (key.startsWith('claude-')) return 'claude'
  if (key.startsWith('gemini-')) return 'gemini'
  return key.split('-')[0]
}

// Import only the explicitly supplied, declarative part of an older model table.
export function legacyTable(text) {
  const roles = Object.create(null)
  let version = 1
  let budget = 'large'
  for (const line of text.split(/\r?\n/)) {
    const v = line.match(/^# defaults: ([123])\s*$/)
    const b = line.match(/^# budget: (unlimited|large|medium|small)\b/)
    if (v) version = Number(v[1])
    else if (b) budget = b[1]
    else if (/^[a-z][a-z ,-]+: /.test(line) && !line.startsWith('description: ')) {
      const i = line.indexOf(': ')
      const key = line.slice(0, i)
      check(!Object.hasOwn(roles, key), 'duplicate role')
      roles[key] = line.slice(i + 2).split(',').map(x => x.trim())
    }
  }
  return { roles, defaults: version, budget }
}

function migrate(role, ids, version, changes) {
  const panel = defaults[role].length > 1
  const has = prefix => ids.some(x => x.startsWith(prefix))
  const before = ids.join()
  if (panel) ids = ids.map(id => /^gemini-4-(?!neon-)/.test(id) ||
    id === 'gemini-4-neon-high' ? gemini : id)
  if (version < 3 && role === 'arena cross-judge pool' && ids.length === 3 &&
      has('claude-fable-') && has('claude-opus-') && has('gemini-')) ids = defaults[role]
  if (version < 2 && has('grok-')) {
    if ((panel && ids.length === 2 && has('claude-opus-')) ||
        (!panel && role !== 'judgment and prose')) ids = defaults[role]
    else ids = ids.map(x => x.startsWith('grok-') ? worker : x)
  }
  if (before !== ids.join()) changes.push({ role, before, after: ids.join() })
  return ids
}

export function preview(request) {
  record(request, 'input')
  check(!(request.legacy && request.current), 'duplicate current table')
  const current = request.legacy ? legacyTable(request.legacy) : record(request.current ?? {}, 'table')
  const version = current.defaults ?? 3
  check([1, 2, 3].includes(version), 'defaults')
  const budget = request.budget ?? (current.budget === 'unlimited' && version < 3 ? 'large' : current.budget) ?? 'large'
  check(costs.has(budget), 'budget')
  const available = request.available ?? []
  check(Array.isArray(available), 'available')
  const byID = new Map()
  for (const model of available) {
    record(model, 'model')
    check(isToken(model.id) && !aliases.has(model.id) && !byID.has(model.id), 'model id')
    check(isToken(model.family) && isToken(model.vendor) && levels.includes(model.effort), 'model details')
    byID.set(model.id, model)
  }
  const saved = record(current.roles ?? {}, 'roles')
  const choices = record(request.choose ?? {}, 'choices')
  for (const role of Object.keys(choices)) check(Object.hasOwn(defaults, role), 'role')
  const dropped = Object.keys(saved).filter(k => !Object.hasOwn(defaults, k))
  const changes = []
  const needed = []
  const roles = {}
  const targets = {}
  for (const [role, preset] of Object.entries(defaults)) {
    const supplied = Object.hasOwn(choices, role)
    const existing = Object.hasOwn(saved, role)
    let ids = supplied ? choices[role] : existing ? saved[role] : preset
    check(Array.isArray(ids) && ids.length && ids.every(isToken), 'role entries')
    if (!supplied && existing && request.legacy) ids = migrate(role, ids, version, changes)
    check(preset.length > 1 || ids.length === 1, 'seat count')
    const base = ['swarm workers', 'arena cross-judge pool'].includes(role) ? 2 : 3
    const goal = Math.max(0, base - costs.get(budget))
    targets[role] = levels[goal]
    roles[role] = ids.map((id, index) => {
      if (aliases.has(id)) return id
      const exact = byID.get(id)
      // Never silently remap an explicit or saved unknown ID to a sibling or another vendor.
      if (!exact && (supplied || (existing && !request.legacy))) {
        needed.push({ role, index, requested: id })
        return null
      }
      const fam = exact?.family ?? family(id)
      const options = available.filter(m => m.family === fam && (!exact || m.vendor === exact.vendor)
        && levels.indexOf(m.effort) <= goal && (fam !== 'claude' || !m.id.startsWith('claude-opus-5-5-') || m.id.endsWith('-fast')))
      options.sort((a, b) => levels.indexOf(b.effort) - levels.indexOf(a.effort) ||
        Number(b.id === id) - Number(a.id === id))
      if (!options.length) {
        needed.push({ role, index, requested: id })
        return null
      }
      return options[0].id
    })
  }
  const parent = request.parentVendor
  check(parent === undefined || isToken(parent), 'parent vendor')
  const judge = roles['arena cross-judge pool'].find(id => {
    const model = byID.get(id)
    return model && parent && parent !== 'unknown' && model.vendor !== 'unknown' &&
      model.vendor.toLowerCase() !== parent.toLowerCase()
  }) ?? null
  return { table: { defaults: 3, budget, roles }, targets, dropped, changes, needed, judge,
    ready: needed.length === 0 }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    check(process.argv.length === 3, 'arguments. Usage: node models.mjs INPUT.json (or - for stdin)')
    const input = JSON.parse(readFileSync(process.argv[2] === '-' ? 0 : process.argv[2], 'utf8'))
    const result = preview(input)
    console.log(JSON.stringify(result, null, 2))
    process.exitCode = result.ready ? 0 : 1
  } catch (error) {
    console.error(error instanceof SyntaxError ? 'Invalid JSON' : error.code ?? error.message)
    process.exitCode = 2
  }
}
