import assert from 'node:assert/strict'
import { mkdtempSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { preprocess, snippet } from './markdown.mts'

test('snippets: a whole file and a dedented section without its markers', () => {
  const dir = mkdtempSync(join(tmpdir(), 'snippet-'))
  writeFileSync(join(dir, 'a.md'), 'one\n<!-- --8<-- [start:s] -->\n  two\n<!-- --8<-- [end:s] -->\n')
  assert.equal(snippet('a.md:s', dir), 'two')
  assert.equal(snippet('a.md', dir), 'one\n  two')
  assert.throws(() => snippet('a.md:nothing', dir), /no section nothing/)
  assert.throws(() => snippet('missing.md', dir), /ENOENT/)
})

test('the source link names the commit, and a page without one runs no git', () => {
  const page = preprocess({ fileContent: '[Source](https://x/tree/@SOURCE_COMMIT@)' }, () => 'abc123')
  assert.equal(page, '[Source](https://x/tree/abc123)')
  assert.equal(preprocess({ fileContent: 'plain' }, () => assert.fail('git ran')), 'plain')
})
