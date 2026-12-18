// The Markdown of the pages before Docusaurus reads it (markdown.preprocessor in docusaurus.config.ts):
// - a line `--8<-- "path"` or `--8<-- "path:name"` takes that file, or the lines between `--8<-- [start:name]` and
//   `--8<-- [end:name]` (dedented); paths are from the repository root. build.py --guide writes guide/generated/.
// - @SOURCE_COMMIT@ becomes the commit the site is built from, for the configurator's source link (AGPL section 13).
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

export const ROOT = fileURLToPath(new URL('../..', import.meta.url))
const SNIPPET = /^([ \t]*)--8<-- "([^"]+)"[ \t]*$/gm
const SECTION = /--8<-- \[(start|end):[\w-]+\]/

const dedent = (lines: string[]): string[] => {
  const indent = Math.min(...lines.filter((l) => l.trim()).map((l) => l.match(/^[ \t]*/)?.[0].length ?? 0))
  return Number.isFinite(indent) ? lines.map((l) => l.slice(indent)) : lines
}

/** The lines a snippet names: the whole file or a section, without any section marker. */
export function snippet(spec: string, root = ROOT): string {
  const [file = '', section] = spec.split(':')
  let lines = readFileSync(join(root, file), 'utf8').replace(/\n$/, '').split('\n')
  if (section !== undefined) {
    const start = lines.findIndex((l) => l.includes(`--8<-- [start:${section}]`))
    const end = lines.findIndex((l, i) => i > start && l.includes(`--8<-- [end:${section}]`))
    if (start < 0 || end < 0) throw new Error(`snippet ${spec}: no section ${section}`)
    lines = dedent(lines.slice(start + 1, end))
  }
  return lines.filter((l) => !SECTION.test(l)).join('\n')
}

/** A build outside a git clone fails: the source link must name a commit. */
const commit = (): string => execFileSync('git', ['rev-parse', 'HEAD'], { cwd: ROOT, encoding: 'utf8' }).trim()

export function preprocess({ fileContent }: { fileContent: string }, sourceCommit = commit): string {
  const page = fileContent.replace(SNIPPET, (_, indent: string, spec: string) =>
    snippet(spec).replace(/^(?=.)/gm, indent),
  )
  return page.includes('@SOURCE_COMMIT@') ? page.replaceAll('@SOURCE_COMMIT@', sourceCommit()) : page
}
