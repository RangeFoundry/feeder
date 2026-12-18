// biome-ignore lint/correctness/noUndeclaredDependencies: Docusaurus alias, provided by @docusaurus/core
import Link from '@docusaurus/Link'
// biome-ignore lint/correctness/noUndeclaredDependencies: Docusaurus alias for the theme's own component
import Heading from '@theme/Heading'
import type { ReactNode } from 'react'

/** The 404 page: one sentence with the two ways in. */
export default function NotFoundContent({ className }: { className?: string }): ReactNode {
  return (
    <main className={`not-found container margin-vert--xl ${className ?? ''}`}>
      <Heading as="h1">Page not found</Heading>
      <p>
        This page does not exist. Start at the <Link to="/">Introduction</Link> or open the{' '}
        <Link to="/bom/">BOM</Link>.
      </p>
    </main>
  )
}
