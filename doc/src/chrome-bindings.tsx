import { defineChromeBindings } from '@takazudo/zudo-doc/chrome-bindings';
import { circuitDocMdxExtras } from '@takazudo/zudo-circuit-doc/mdx-extras';
import { encodeState, initialState, type StageDefinition } from '@takazudo/zudo-model-stage';
import pins from '../../.circuit-cache/pads.json';
import sidebars from './sidebars';

const viewer = '/docs/assembly/';
// encodeState leaves out defaults, and the board's own definition changes none of them.
const stage: StageDefinition = { version: 1, title: 'zudo-bus', sources: [{ id: 'bus' }] };
type Placement = { ref: string; points: [string, number, number][] };

/** Opens the assembly with this part selected, and in view above or beside its card. */
function partLink(ref: string, points: Placement['points']) {
  const xs = points.map(([, x]) => x);
  const ys = points.map(([, , y]) => y);
  const [left, right, top, bottom] = [
    Math.min(...xs),
    Math.max(...xs),
    Math.min(...ys),
    Math.max(...ys),
  ];
  const height = 28 + 2 * Math.max(right - left, bottom - top);
  const state = encodeState({ ...initialState(stage), selected: ref }, stage, {
    // On a phone the card covers the lower 60% of the view, so aim below the part. The camera
    // stands plumb over it, because a taller neighbor would hide it from any other side.
    target: [(left + right) / 2, -(top + bottom) / 2 - height * 0.3, 0],
    azimuth: 0,
    elevation: 0.15,
    height,
  });
  return `${viewer}?stage-assembly=${state}#assembly`;
}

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
        <a href={partLink(designator, points)}>Find {designator} in the assembly</a>
      </figcaption>
    </figure>
  );
}

function EvidenceAnchor({ id }: { id: string }) {
  const anchor = circuitDocMdxExtras.EvidenceAnchor({ id });
  if (id === 'integration-index') {
    return (
      <>
        {anchor}
        <p id="bench-acceptance-sequence">
          <a href="/docs/verification/integration/#bench-acceptance-sequence">
            Bench acceptance sequence
          </a>
        </p>
        <p id="reusable-records">
          <a href="/docs/verification/integration/#reusable-records">Reusable records</a>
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
  sidebarsConfig: sidebars,
  homeExtras: () => (
    <a class="text-fg underline hover:text-accent" href={viewer}>
      Interactive assembly
    </a>
  ),
  mdxExtras: { ...circuitDocMdxExtras, EvidenceAnchor },
});
