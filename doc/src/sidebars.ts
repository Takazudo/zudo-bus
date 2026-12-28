// Keys are the header's categoryMatch values. `items: []` keeps the filesystem tree, and
// "configured" makes each section the furthest that "Broaden tree" can go.
import type { SidebarDefinition, SidebarsConfig } from '@takazudo/zudo-doc/sidebar-utils';

const section = (): SidebarDefinition => ({ items: [], scopeRoot: 'configured' });

const sidebars: SidebarsConfig = {
  overview: section(),
  build: section(),
  design: section(),
  verification: section(),
  components: section(),
  assembly: section(),
  'how-to': section(),
};

export default sidebars;
