import type { WrapperProps } from '@docusaurus/types'
import Navbar from '@theme-original/Navbar'
import type NavbarType from '@theme/Navbar'

// The navbar with the band of hairlines under it (src/css/site.css), decoration only
export default function NavbarWrapper(props: WrapperProps<typeof NavbarType>) {
  return (
    <>
      <Navbar {...props} />
      <div className="feeder-band" aria-hidden="true" />
    </>
  )
}
