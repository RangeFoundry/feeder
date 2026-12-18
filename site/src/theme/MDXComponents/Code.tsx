import Code from '@theme-original/MDXComponents/Code'
import type { WrapperProps } from '@docusaurus/types'
import type CodeType from '@theme/MDXComponents/Code'
import CodeInline from '@theme/CodeInline'

type Props = WrapperProps<typeof CodeType> & { 'data-wrap'?: string }

// Inline code with the <wbr> of scripts/table-layout.mts stays inline: Docusaurus takes code with any element in it
// for a code block
export default function CodeWrapper(props: Props) {
  return props['data-wrap'] === undefined ? <Code {...props} /> : <CodeInline {...props} />
}
