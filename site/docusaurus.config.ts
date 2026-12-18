import { execFileSync } from 'node:child_process'
import { cpSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'
import type { Options as DocsOptions } from '@docusaurus/plugin-content-docs'
import type { Options as ThemeOptions } from '@docusaurus/theme-classic'
import type { UserThemeConfig } from '@docusaurus/theme-common'
import type { Config } from '@docusaurus/types'
import { copyConfiguratorFiles } from './scripts/configurator-files.mts'
import { preprocess, ROOT } from './scripts/markdown.mts'
import { repoFacts } from './scripts/repo-facts.mts'
import tableLayout from './scripts/table-layout.mts'
import site from './site.json'

// GitHub Pages: pages.yml builds the newest release at the root and main under /feeder/next/ with SITE_NEXT=true
const baseUrl = process.env.SITE_NEXT === 'true' ? `${site.baseUrl}next/` : site.baseUrl
const repo = `https://github.com/${site.repo}`
// the config loader (jiti) has import.meta.url, not import.meta.resolve
const require = createRequire(import.meta.url)
// the logos, icon and social image of @rangefoundry/brand, served from the site root
const brand = dirname(require.resolve('@rangefoundry/brand/feeder/feeder-icon.svg'))

const config = async (): Promise<Config> => ({
  title: site.title,
  tagline: site.description,
  url: site.url,
  baseUrl,
  trailingSlash: true,
  titleDelimiter: '-',
  favicon: 'feeder-icon.svg',
  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  // .md pages are CommonMark with their HTML; the pages with a BuildGuide component are MDX. The preprocessor takes
  // the generated snippets of build.py --guide and the configurator's source commit (scripts/markdown.mts).
  markdown: { format: 'detect', preprocessor: preprocess, hooks: { onBrokenMarkdownLinks: 'throw' } },
  // the renders of the home page and the brand files
  staticDirectories: ['static', brand],
  // the search box of src/theme/SearchBar.tsx: it reads the index next to this script
  stylesheets: [`${baseUrl}pagefind/pagefind-component-ui.css`],
  scripts: [{ src: `${baseUrl}pagefind/pagefind-component-ui.js`, defer: true }],
  // the configurator page's form (src/configurator.js)
  clientModules: ['./src/configurator.js'],
  // the pieces of the classic preset the site uses, without its blog, pages, SVG-as-component and search plugins
  themes: [
    [
      '@docusaurus/theme-classic',
      { customCss: [require.resolve('@rangefoundry/brand/feeder/feeder-theme.css'), './src/css/site.css'] } satisfies ThemeOptions,
    ],
  ],
  plugins: [
    [
      '@docusaurus/plugin-content-docs',
      // the pages are guide/ of the repository; guide/generated/ holds the snippets and downloads build.py writes
      {
        path: '../guide',
        routeBasePath: '/',
        sidebarPath: './sidebars.ts',
        exclude: ['generated/**'],
        rehypePlugins: [tableLayout],
      } satisfies DocsOptions,
    ],
    '@docusaurus/plugin-sitemap',
    // build/guide/buildguide.json comes from build.py --guide; the build validates and checks it
    ['@landinhaus/docusaurus-plugin-buildguide', { data: '../build/guide/buildguide.json' }],
    ({ siteDir }) => ({
      name: 'build-files',
      postBuild: ({ outDir }) => {
        // the configurator's files next to its page (scripts/configurator-files.mts)
        copyConfiguratorFiles(ROOT, outDir)
        // the assembly downloads of build.py --guide (STEP and 3MF), linked from the assembly page
        cpSync(join(ROOT, 'guide/generated/assembly'), join(outDir, 'generated/assembly'), { recursive: true })
        // the search index of the built site (scripts/search.mts), in its own process: the config loader cannot
        // require the ESM-only pagefind package
        execFileSync(process.execPath, ['scripts/search.mts', outDir], { cwd: siteDir, stdio: 'inherit' })
      },
    }),
  ],
  themeConfig: {
    // the link preview of every page
    image: 'feeder-light-1280x640.png',
    metadata: [
      { name: 'twitter:card', content: 'summary_large_image' },
      { property: 'og:image:width', content: '1280' },
      { property: 'og:image:height', content: '640' },
      // the browser bar in the page color of each scheme
      { name: 'theme-color', content: '#f2eee6', media: '(prefers-color-scheme: light)' },
      { name: 'theme-color', content: '#1a1815', media: '(prefers-color-scheme: dark)' },
    ],
    navbar: {
      // the wordmark names the site: dark ink on the light navbar, light on the dark one
      logo: { alt: site.title, src: 'feeder-light.svg', srcDark: 'feeder-dark.svg' },
      items: [
        // read once per build, the browser makes no request to GitHub
        { type: 'custom-repo', repo: site.repo, facts: await repoFacts(site.repo), position: 'right' },
        { type: 'search', position: 'right' },
      ],
    },
    footer: {
      links: [
        { label: 'Source on GitHub', href: repo },
        { label: 'Licenses', href: `${repo}#license` },
      ],
    },
    colorMode: { respectPrefersColorScheme: true },
    // code in the token colors: one color for every token keeps 4.5:1 in both schemes
    prism: { theme: { plain: { color: 'var(--ink)', backgroundColor: 'var(--surface)' }, styles: [] } },
  } satisfies UserThemeConfig,
})

export default config
