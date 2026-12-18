import assert from 'node:assert/strict'
import test from 'node:test'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { main, parseArgs } from '../../distribution/plugins/pstack/skills/poteto-mode/scripts/watch-pr/cli.ts'
import { orderStack, parseReviewThreadPage, parseFastCheck, resolveChecks,
  resolveReviewThreads, WatcherQueryError } from '../../distribution/plugins/pstack/skills/poteto-mode/scripts/watch-pr/github.ts'

const context = {owner:'fixture',repo:'local', number:1}
const clean = {mergeable:'MERGEABLE',mergeStateStatus:'CLEAN',reviewDecision:'APPROVED',
  headRefOid:'head',headRefName:'topic',baseRefName:'main',state:'OPEN',mergedAt:null,isDraft:false}
const merged = {state:'MERGED',mergedAt:'2026-12-01T00:00:00Z'}
const pass = parseFastCheck({name:'build',state:'SUCCESS',bucket:'pass'})
const fail = {...pass,kind:'failed',reportedState:'FAILURE'}
const pending = {...pass,kind:'pending',reportedState:'PENDING'}
const open = (number,headRefName,baseRefName,isCrossRepository=false)=>({number,headRefName,baseRefName,isCrossRepository})
const stack=[open(1,'one','main'),open(2,'two','one'),open(3,'three','two')]

async function watch(options={}, argv=[]) {
  const {facts={},checks=[pass],threads=[],rollups=[{oid:'head',state:'SUCCESS'}],custom={}}=options
  const reader = {
    pullRequest: async ctx => ({context:ctx,...clean,...facts}),
    openPullRequests: async ()=>stack,
    reviewThreadPage: async ()=>({threads,endCursor:null}),
    checksFastPath: async ()=>({kind:'checks',checks}),
    checkRollupPage:async()=>({checks:[],endCursor:null}),
    commitRollups:async()=>rollups,
    ...custom
  }
  let now=0
  let output=''
  const runtime = {reader,clock:{now:()=>now,observedAt:()=>new Date(now*1000).toISOString(),
      sleep:async seconds=>{now+=seconds;assert.ok(now<1000)}},
    stdout:v=>{output+=v},stderr:v=>{throw new Error(v)}}
  const code = await main(['--owner','fixture','--repo','local','--pr','1','--timeout','2',...argv],runtime)
  if (argv.includes('--pretty')) return {code, output}
  const events = output.trim().split('\n').map(s=>JSON.parse(s))
  const last = events.at(-1)
  assert.equal(last.exitCode, code)
  assert.equal(last.terminal, true)
  return {code,last,events,now}
}

test('T15 real entry requires explicit live scope before any service call',()=>{
  const dir=fileURLToPath(new URL('../../distribution/plugins/pstack/skills/poteto-mode/scripts/watch-pr/',import.meta.url))
  const exec = args => process.platform==='win32' ?
    spawnSync(process.execPath,[dir+'main.mjs',...args],{encoding:'utf8'}) :
    spawnSync(dir+'watch-pr',args,{encoding:'utf8'})
  assert.equal(exec(['--help']).status,0)
  for(const a of [[],['--status-only'],['--live','--owner','unsafe-owner','--repo','a/b','--pr','1'],
    ['--owner','x','--repo','y','--pr','1'],['--live','--owner','x','--repo','y','--queued-stack','--stack-prs','1']])
    assert.equal(exec(a).status,64)
  for(const a of [['--pr','-1'],['--pr','3','--pr','4'],['--interval','0'],['--stack','--queued-stack'],
                 ['--queued-stack','--stack-prs','1,1'],['--pr','9007199254740993']])
    assert.throws(()=>parseArgs(a,false))
})

test('T15 check versus drive, refusal, conflicts, stale head, missing coverage',async()=>{
  assert.equal((await watch()).last.kind,'READY')
  for(const facts of [{mergeStateStatus:'BLOCKED'},{mergeStateStatus:'BEHIND'},{isDraft:true},
    {mergeable:'UNKNOWN'},{reviewDecision:'CHANGES_REQUESTED'},{reviewDecision:'REVIEW_REQUIRED'},
    {state:'CLOSED'},{headRefOid:'new'}]) assert.equal((await watch({facts})).code,6)
  const only = {facts:{mergeStateStatus:'BLOCKED'}}
  assert.equal((await watch(only,['--status-only'])).last.kind,'STATUS')
  assert.match((await watch(only,['--status-only','--pretty'])).output,/hold:/)
  assert.equal((await watch({checks:[fail]})).code,4)
  assert.equal((await watch({facts:{mergeStateStatus:'BLOCKED'},rollups:[{oid:'head',state:'ERROR'}]})).code,4)
  assert.equal((await watch({facts:{mergeable:'CONFLICTING'},checks:[fail]})).code,2)
  assert.equal((await watch({threads:[{id:'t',firstComment:null,resolved:false}],checks:[fail]})).code,3)
  assert.equal((await watch({checks:[{...pass,kind:'skipped'}]})).code,6)
  assert.equal((await watch({checks:[pending]})).code,5)
  assert.equal((await watch({checks:[]},['--max-query-errors','1'])).code,7)
  assert.equal((await watch({facts:{state:'MERGED'}})).code,7)
  let calls=0
  const changed = await watch({custom:{pullRequest:async context=>({context,...clean,headRefOid:String(++calls)})}})
  assert.equal(changed.code,7)
  assert.equal(calls,2)
})

test('T15 paginated replies keep the first author and the latest text',async()=>{
  const comment = body=>({body,author:{login:'reviewer'},createdAt:'2026-12-18T00:00:00Z',line:2,path:'file'})
  const page = (cursor, threads=[])=>({data:{repository:{pullRequest:{reviewThreads:{nodes:threads,pageInfo:{
    hasNextPage:cursor!==null,endCursor:cursor}}}}}})
  const last = {id:'t',isResolved:false,comments:{nodes:[comment('first')]},latest:{nodes:[comment('latest')]}}
  const rows = await resolveReviewThreads({reviewThreadPage:async(_,after)=>
    parseReviewThreadPage(after===null?page('n'):page(null,[last]))},context)
  assert.equal(rows[0].firstComment.body,'first')
  assert.equal(rows[0].latestComment.body,'latest')
  await assert.rejects(resolveReviewThreads({reviewThreadPage:async()=>parseReviewThreadPage(page('n'))},context),WatcherQueryError)
  await assert.rejects(resolveChecks({checksFastPath:async()=>({kind:'checks',checks:[]}),
    checkRollupPage:async()=>({checks:[pass],endCursor:'n'})},context),WatcherQueryError)
  assert.throws(()=>parseReviewThreadPage(page('')),WatcherQueryError)
})

test('T15 fork and cycle are not local ancestry',()=>{
  const rows=orderStack(context,[...stack,open(7,'main','stable',true)])
  assert.deepEqual(rows.map(p=>p.number),[1,2,3])
  assert.throws(()=>orderStack(context,[open(1,'a','b'),open(2,'b','a')]),WatcherQueryError)
})

test('T16 connected stack, fixed queue, failed middle, hold and completion',async()=>{
  const queue=['--queued-stack','--base','main','--stack-prs','1,2,3']
  const seen = new Set()
  const broken={custom:{checksFastPath:async ctx=>{
    seen.add(ctx.number)
    return {kind:'checks',checks:ctx.number===2?[fail]:[pass]}}}}
  assert.equal((await watch(broken,['--stack'])).code,4)
  assert.deepEqual([...seen],[1,2,3])
  assert.equal((await watch(broken,queue)).code,4)
  const stalled=await watch({},queue)
  assert.equal(stalled.code,5)
  assert.equal(stalled.now,2)
  const done=await watch({facts:merged},queue)
  assert.equal(done.last.kind,'COMPLETE')
  assert.equal(done.last.merged.length,3)
})

test('T14/T15 no additional observation after sleeping to the deadline', async()=>{
  let checks=0
  const a=await watch({custom:{checksFastPath:async()=>({kind:'checks',checks:[++checks===1?pending:pass]})}})
  assert.equal(a.code,5)
  assert.equal(checks,1)
  assert.equal(a.now,2)
  let failed=0
  const b=await watch({custom:{pullRequest:async ctx=>{
    if(!failed++) throw new WatcherQueryError({kind:'json-parse',retryable:true,detail:'missing'})
    return {context:ctx,...clean}
  }}})
  assert.equal(b.code,5)
  assert.equal(failed,1)
  let observations=0
  const c=await watch({custom:{pullRequest:async ctx=>({context:ctx,...clean,...(++observations>2?merged:{})})}},
    ['--queued-stack','--base','main','--stack-prs','1'])
  assert.equal(c.code,5)
  assert.equal(observations,2)
})

