import type { SidebarsConfig } from '@docusaurus/plugin-content-docs'

// The pages in reading order; the footer's previous and next links follow it
export default {
  guide: [
    { type: 'doc', id: 'index', label: 'Introduction' },
    { type: 'doc', id: 'configurator', label: 'Configurator' },
    { type: 'doc', id: 'bom', label: 'BOM' },
    { type: 'doc', id: 'assembly', label: 'Assembly' },
    { type: 'doc', id: 'wiring', label: 'Wiring' },
    { type: 'doc', id: 'safety', label: 'Safety and first run' },
    { type: 'doc', id: 'tilt', label: 'Tilt and capacity' },
    { type: 'doc', id: 'troubleshooting', label: 'Troubleshooting' },
  ],
} satisfies SidebarsConfig
