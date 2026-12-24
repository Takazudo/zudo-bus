import { defineConfig } from 'zfb/config';
import { zudoDoc } from '@takazudo/zudo-doc/config';

const site = zudoDoc({
  siteName: 'zudo-bus',
  siteDescription:
    'Twelve Eurorack outputs for one regulated supply. Review the circuit, assembly and prototype checks.',
  logo: '/img/logo.svg',
  favicon: {
    svg: '/favicon.svg',
    ico: '/favicon.ico',
    png32: '/favicon-32x32.png',
    png16: '/favicon-16x16.png',
  },
  metaTags: {
    description: true,
    keywords: false,
    ogImage: '/img/social-card.png',
    ogSiteName: true,
    twitterCard: 'summary_large_image',
  },
  siteUrl: 'https://zudo-bus.zudolab.dev',
  githubUrl: 'https://github.com/Takazudo/zudo-bus',
  defaultLocale: 'en',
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
    {
      label: 'Project',
      path: '/docs/overview',
      children: [
        { label: 'Project index', path: '/docs/overview', categoryMatch: 'overview' },
        { label: 'Guides', path: '/docs/how-to', categoryMatch: 'how-to' },
        { label: 'Design notes', path: '/docs/inbox', categoryMatch: 'inbox' },
        { label: 'Learning', path: '/docs/learning', categoryMatch: 'learning' },
        { label: 'Footprints', path: '/docs/misc', categoryMatch: 'misc' },
      ],
    },
    { label: 'Components', path: '/docs/components', categoryMatch: 'components' },
    { label: '3D assembly', path: '/docs/assembly' },
  ],
  headerRightItems: [
    { type: 'component', component: 'github-link' },
    { type: 'component', component: 'theme-toggle' },
    { type: 'component', component: 'search' },
  ],
});

// The built HTML checker resolves IDs rendered by EvidenceAnchor.
delete site.markdown?.features?.linkValidation;
export default defineConfig(site);
