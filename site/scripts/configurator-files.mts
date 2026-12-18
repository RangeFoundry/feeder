// Copies the configurator's print files and manifest.json (build/configurator/ from build.py --configurator) into the
// built site next to the configurator page. Without a full configurator build it copies the metadata-only
// build/guide/manifest.json (build.py --guide), so the page keeps its options and parts-to-buy list without print files.
import { copyFileSync, existsSync, mkdirSync, readdirSync } from 'node:fs'
import { join } from 'node:path'

/** The files copied, or none when neither build is present. */
export function copyConfiguratorFiles(root: string, outDir: string): string[] {
  const dest = join(outDir, 'configurator', 'data')
  const full = join(root, 'build', 'configurator')
  const meta = join(root, 'build', 'guide', 'manifest.json')
  const files = existsSync(join(full, 'manifest.json'))
    ? [
        ...readdirSync(full)
          .filter((f) => f.endsWith('.stl'))
          .map((f) => join(full, f)),
        join(full, 'manifest.json'),
        join(full, 'LICENSE.txt'),
      ]
    : existsSync(meta)
      ? [meta]
      : []
  if (files.length) mkdirSync(dest, { recursive: true })
  for (const file of files) copyFileSync(file, join(dest, file.split(/[\\/]/).pop() ?? ''))
  return files
}
