import { defineChromeBindings } from '@takazudo/zudo-doc/chrome-bindings';
import { circuitDocMdxExtras } from '@takazudo/zudo-circuit-doc/mdx-extras';
import pins from '../../.circuit-cache/pads.json';

const viewer = '/pj/zudo-bus/assets/bus-preview/bus-3d.html';
type Placement = { ref: string; points: [string, number, number][] };

function PinDiagram({ designator, points }: { designator: string; points: Placement['points'] }) {
  const xs = points.map(([, x]) => x);
  const ys = points.map(([, , y]) => y);
  const width = Math.max(...xs) - Math.min(...xs) + 2;
  const height = Math.max(...ys) - Math.min(...ys) + 2;
  const viewBox = [Math.min(...xs) - 1, Math.min(...ys) - 1, width, height].join(' ');
  return (
    <figure>
      <svg
        role="img"
        aria-label={designator + ' pad centers viewed from above'}
        viewBox={viewBox}
        width="100%"
        height="112"
        preserveAspectRatio="xMinYMid meet"
      >
        {points.map(([pin, x, y]) => (
          <g key={pin}>
            <circle
              cx={x}
              cy={y}
              r="0.53"
              fill={pin === '1' ? 'var(--color-accent)' : 'currentColor'}
            />
            <text
              x={x}
              y={y + 0.19}
              style={{ 'font-size': '0.56px' }}
              text-anchor="middle"
              fill="var(--color-bg)"
            >
              {pin}
            </text>
          </g>
        ))}
      </svg>
      <figcaption>
        Pad centers in board orientation, viewed from above. Symbols omit land dimensions.{' '}
        <a href={viewer + '?ref=' + designator}>Find {designator} in the assembly</a>
      </figcaption>
    </figure>
  );
}

function EvidenceAnchor({ id }: { id: string }) {
  // ZFB already gives the integration rule's h2 the same fragment ID.
  if (id.startsWith('rule-')) return null;
  const anchor = circuitDocMdxExtras.EvidenceAnchor({ id });
  if (id === 'integration-index') {
    return (
      <>
        {anchor}
        <p id="bench-acceptance-sequence">
          <a href="/pj/zudo-bus/docs/overview/integration/#bench-acceptance-sequence">
            Bench acceptance sequence
          </a>
        </p>
        <p id="reusable-records">
          <a href="/pj/zudo-bus/docs/overview/integration/#reusable-records">Reusable records</a>
        </p>
      </>
    );
  }
  if (id === 'components-corpus') {
    return (
      <>
        {anchor}
        <span id="component-categories" />
        <span id="pages-in-this-category" />
      </>
    );
  }
  const legacy = id.endsWith('-review-1')
    ? 'verified-component-facts'
    : id.endsWith('-decision-1')
      ? 'decisions-for-this-board'
      : id.endsWith('-check-1')
        ? 'open-checks--hardware-untested'
        : null;
  if (legacy)
    return (
      <>
        {anchor}
        <span id={legacy} class="zcd-evidence-anchor" />
      </>
    );
  if (!Object.hasOwn(pins, id)) return anchor;
  const placement = pins[id as keyof typeof pins] as Placement;
  const part = id.split('-')[1];
  const first = Object.keys(pins).find((key) => key.startsWith('pin-' + part + '-'));
  return (
    <>
      {anchor}
      {id === first ? <span class="zcd-evidence-anchor" id="fitted-pin-map" /> : null}
      <PinDiagram designator={placement.ref} points={placement.points} />
    </>
  );
}

export const chromeBindings = defineChromeBindings({
  homeExtras: () => (
    <a class="text-fg underline hover:text-accent" href={viewer}>
      Interactive assembly
    </a>
  ),
  mdxExtras: { ...circuitDocMdxExtras, EvidenceAnchor },
});
