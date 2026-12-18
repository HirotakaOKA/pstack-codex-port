import { test } from 'node:test'
import assert from 'node:assert/strict'
import { candidates } from '../../distribution/plugins/pstack/programs.mjs'

test('Resolve known tools via absolute PATH directories only on both path grammars', () => {
  assert.deepEqual(candidates('gh', '::.:here:/dir:/opt/空 白:/dir/./', '/dir', 'linux'),
                   ['/opt/空 白/gh'])
  assert.deepEqual(candidates('git', ';;C:;.;c:\\dir;\\dir;P:relative;"C:\\Program Files\\Git\\cmd";D:\\例;\\\\remote\\share', 'C:\\Dir', 'win32'),
                   ['C:\\Program Files\\Git\\cmd\\git.exe', 'D:\\例\\git.exe'])
  assert.deepEqual(candidates('java','C:\\Tools;C:\\Tools\\junk\\..','c:\\tools','win32'),[])
  assert.throws(() => candidates('other','/bin','/tmp','linux'),/Unknown tool/)
})
