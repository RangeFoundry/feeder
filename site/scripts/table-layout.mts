// Phone layout for tables and inline code, as a rehype plugin of the docs (docusaurus.config.ts):
// - inline code gets a <wbr> after each dot between names (`case_plate.pocket_clearance`), so it wraps there and not
//   mid-word, and `data-wrap`, so src/theme/MDXComponents/Code.tsx keeps it inline;
// - a table with a long cell gets `data-stack` and a `data-label` (its column header) on every cell: src/css/site.css
//   shows it as one block per row on a phone.
// biome-ignore lint/suspicious/noExplicitAny: HAST nodes, read by their type and tag name
type Node = any

const STACK_FROM = 60 // characters in the longest cell
const STACK_ROW = 50 // sum of the widest cell per column: multi-column tables wider than a phone screen
const DOT = /(?<=[A-Za-z_])\.(?=[A-Za-z_])/

const text = (node: Node): string =>
  node.type === 'text' ? node.value : (node.children ?? []).map(text).join('').trim()
const elements = (node: Node, tag: string): Node[] =>
  (node.children ?? []).flatMap((c: Node) =>
    c.type === 'element' ? (c.tagName === tag ? [c] : elements(c, tag)) : [],
  )

function wrapCode(code: Node): void {
  if (!code.children.some((c: Node) => c.type === 'text' && DOT.test(c.value))) return
  code.properties = { ...code.properties, dataWrap: '' }
  code.children = code.children.flatMap((c: Node) =>
    c.type === 'text'
      ? c.value
          .split(DOT)
          .flatMap((part: string, i: number) => [
            ...(i ? [{ type: 'text', value: '.' }, { type: 'element', tagName: 'wbr', properties: {}, children: [] }] : []),
            { type: 'text', value: part },
          ])
      : [c],
  )
}

function stack(table: Node): void {
  const labels = elements(table, 'th').map(text)
  if (!labels.length) return
  const rows = elements(table, 'tr').filter((r) => elements(r, 'td').length)
  const widths = labels.map((l) => l.length)
  let longest = 0
  for (const row of rows)
    elements(row, 'td').forEach((cell, i) => {
      const width = text(cell).length
      longest = Math.max(longest, width)
      if (i < widths.length) widths[i] = Math.max(widths[i] ?? 0, width)
    })
  if (longest < STACK_FROM && widths.reduce((a, b) => a + b, 0) < STACK_ROW) return
  table.properties = { ...table.properties, dataStack: '' }
  for (const row of rows)
    elements(row, 'td').forEach((cell, i) => {
      cell.properties = { ...cell.properties, dataLabel: labels[i] ?? '' }
    })
}

function visit(node: Node, inPre: boolean): void {
  if (node.type === 'element' && node.tagName === 'code' && !inPre) wrapCode(node)
  if (node.type === 'element' && node.tagName === 'table') stack(node)
  for (const child of node.children ?? []) visit(child, inPre || node.tagName === 'pre')
}

export default function tableLayout() {
  return (tree: Node): void => visit(tree, false)
}
