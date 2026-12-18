import assert from 'node:assert/strict'
import { test } from 'node:test'
import tableLayout from './table-layout.mts'

type H = { type: string; tagName?: string; value?: string; properties?: Record<string, string>; children?: H[] }
const el = (tagName: string, children: H[] = [], properties: Record<string, string> = {}): H => ({ type: 'element', tagName, properties, children })
const t = (value: string): H => ({ type: 'text', value })
const run = (tree: H): H => {
  tableLayout()(tree)
  return tree
}

test('inline code breaks after a dot between names, code blocks stay as they are', () => {
  const code = el('code', [t('case_plate.pocket_clearance 1.5')])
  const block = el('pre', [el('code', [t('a.b')])])
  run(el('div', [code, block]))
  assert.deepEqual(code.children, [t('case_plate'), t('.'), el('wbr'), t('pocket_clearance 1.5')])
  assert.equal(code.properties?.dataWrap, '')
  assert.deepEqual(block.children?.[0]?.children, [t('a.b')])
  const plain = el('code', [t('build.py --guide 1.5')])
  run(plain)
  assert.deepEqual(plain.children, [t('build'), t('.'), el('wbr'), t('py --guide 1.5')])
  const none = el('code', [t('1.5 mm')])
  run(none)
  assert.deepEqual([none.children, none.properties], [[t('1.5 mm')], {}])
})

test('a table with a long cell stacks with each cell labelled, a short one stays', () => {
  const table = (cell: string) =>
    el('table', [el('thead', [el('tr', [el('th', [t('Part')]), el('th', [t('Note')])])]), el('tbody', [el('tr', [el('td', [t('A')]), el('td', [t(cell)])])])])
  const long = run(table('x'.repeat(60)))
  assert.equal(long.properties?.dataStack, '')
  assert.deepEqual(long.children?.[1]?.children?.[0]?.children?.map((c) => c.properties), [{ dataLabel: 'Part' }, { dataLabel: 'Note' }])
  const short = run(table('short'))
  assert.equal('dataStack' in (short.properties ?? {}), false)
})
