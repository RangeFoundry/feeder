import assert from 'node:assert/strict'
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { copyConfiguratorFiles } from './configurator-files.mts'

test('the metadata manifest without a full build, the full build over it once there', () => {
  const root = mkdtempSync(join(tmpdir(), 'configurator-'))
  const out = join(root, 'out')
  const data = join(out, 'configurator', 'data')
  assert.deepEqual(copyConfiguratorFiles(root, out), [])
  mkdirSync(join(root, 'build', 'guide'), { recursive: true })
  writeFileSync(join(root, 'build', 'guide', 'manifest.json'), '{"kind": "metadata"}')
  copyConfiguratorFiles(root, out)
  assert.equal(readFileSync(join(data, 'manifest.json'), 'utf8'), '{"kind": "metadata"}')
  mkdirSync(join(root, 'build', 'configurator'))
  writeFileSync(join(root, 'build', 'configurator', 'manifest.json'), '{"kind": "full"}')
  writeFileSync(join(root, 'build', 'configurator', 'LICENSE.txt'), 'license')
  writeFileSync(join(root, 'build', 'configurator', 'abc.stl'), 'stl')
  copyConfiguratorFiles(root, out)
  assert.equal(readFileSync(join(data, 'manifest.json'), 'utf8'), '{"kind": "full"}')
  assert.equal(readFileSync(join(data, 'abc.stl'), 'utf8'), 'stl')
})
