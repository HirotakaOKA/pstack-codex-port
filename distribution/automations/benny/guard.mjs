// Evaluate supplied evidence only. There is deliberately no transport or credential access.
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const hold = reason => ({ state: 'hold', reason })
const draft = next => ({ state: 'draft-only', next })
const identifier = x => typeof x === 'string' && /^[A-Z0-9_-]{1,64}$/.test(x)

export function assess(x) {
  if (!x || !['triage', 'reproduce'].includes(x.stage)) throw new Error('stage')
  if (!identifier(x.channel) || x.channel !== x.expectedChannel ||
      typeof x.root !== 'string' || !/^\d{1,20}\.\d{6}$/.test(x.root) ||
      x.root !== x.parent || x.parentPresent !== true || x.topLevel !== true) return hold('source')
  if (x.workerHasSlack !== false || x.isolationVerified !== true) return hold('isolation')
  if (x.trackerAccepted === true && x.replyConfirmed !== true) return hold('reconcile-compensation')
  if (x.replyConfirmed !== false || x.duplicate !== false || x.priorUnknown !== false || x.trackerAccepted !== false) return hold('dedupe')
  if (x.withinBudget !== true || x.objection !== false) return hold('stop')
  if (x.stage === 'triage') {
    if (x.verdictCount !== 0 || x.classificationVerified !== true) return hold('verdict')
    return draft('one-thread-verdict')
  }
  if (x.verdictParent !== x.root || !identifier(x.sender) || x.sender !== x.trustedSender || x.verdictCount !== 1 ||
      !Array.isArray(x.markers) || x.markers.length !== 1 ||
      !['bug', 'performance'].includes(x.markers[0])) return hold('identity-or-marker')
  if (x.assigned !== false) return hold('owner')
  if (x.controlVerified !== true) return hold('control')
  if (x.existingFix === true) return draft('verify-existing-fix')
  if (x.existingFix !== false) return hold('artifact')
  if (x.reproduced === false) return draft('reproduction-report')
  if (x.reproduced !== true || !Number.isSafeInteger(x.baselineRuns) || x.baselineRuns < 2 ||
      x.evidenceVerified !== true) return hold('reproduction-evidence')
  if (!Number.isSafeInteger(x.patchedRuns) || x.patchedRuns < 2 ||
      x.rootCauseVerified !== true || x.regressionChecks !== true ||
      x.boundedFix !== true || x.fixVerified !== true ||
      x.rejectionWindowClear !== true || x.draftAllowed !== true) return hold('fix-evidence')
  return draft('draft-pr-description')
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const result = assess(JSON.parse(readFileSync(0, 'utf8')))
    console.log(JSON.stringify(result))
    process.exitCode = result.state === 'hold' ? 1 : 0
  } catch {
    console.error('Expected a JSON event on stdin. See example.json.')
    process.exitCode = 2
  }
}
