import { defineConfig } from 'zfb/config';
import { zudoDoc } from '@takazudo/zudo-doc/config';

const site = zudoDoc({
  siteName: 'zudo-bus',
  siteDescription:
    'Eight Eurorack outputs for one regulated supply. Review the circuit, assembly and prototype checks.',
  logo: '/img/logo.svg',
  siteUrl: 'https://takazudomodular.com',
  githubUrl: 'https://github.com/Takazudo/zudo-bus',
  base: '/pj/zudo-bus/',
  defaultLocale: 'en',
  themePack: 'sumi',
  themePacks: ['sumi'],
  llmsTxt: true,
  dynamicPageTransition: true,
  docHistory: true,
  docHistoryExclude: ['components', 'components/**'],
  bodyFootUtilArea: { docHistory: true, viewSourceLink: false },
  sidebarResizer: true,
  sidebarToggle: true,
  imageEnlarge: true,
  tocToggle: true,
  assetViewer: true,
  assetViewerExclude: ['component-previews/**', 'bus-preview/**'],
  assetViewerIndex: false,
  assetViewerIndexing: false,
  strictContentBridge: true,
  docSources: [],
  chromeBindingsModule: './src/chrome-bindings.tsx',
  headerNav: [
    { label: 'Project', path: '/docs/overview', categoryMatch: 'overview' },
    { label: 'Components', path: '/docs/components', categoryMatch: 'components' },
    { label: 'Guides', path: '/docs/how-to', categoryMatch: 'how-to' },
    {
      label: 'Archive',
      path: '/docs/inbox',
      children: [
        { label: 'Design notes', path: '/docs/inbox', categoryMatch: 'inbox' },
        { label: 'Learning', path: '/docs/learning', categoryMatch: 'learning' },
        { label: 'Footprints', path: '/docs/misc', categoryMatch: 'misc' },
      ],
    },
  ],
  headerRightItems: [
    { type: 'component', component: 'github-link' },
    { type: 'component', component: 'theme-toggle' },
    { type: 'component', component: 'search' },
  ],
});

// The built HTML checker resolves IDs rendered by EvidenceAnchor.
delete site.markdown?.features?.linkValidation;
// Netlify rewrites the base once, serving public files from the artifact root.
site.copyPublicWithBase = false;
export default defineConfig(site);
