# zudo-bus brand

The mark is a shrouded Eurorack header: a keyed shroud, a center rail, and
three rows of contacts on each side. The SVG favicon uses `#111111`, or
`#ffffff` under `prefers-color-scheme: dark`. The PNG and ICO fallbacks use a
black mark on a white backing.

## Social card

[`source/social-card.svg`](source/social-card.svg) owns the approved 03-header-array
composition. It is a self-contained 1200 × 630 path-only SVG: charcoal `#191b1d`
background, the white header mark, the outlined lowercase `zudo-bus` wordmark,
and the header-array ornaments clipped at the outer edges. The opaque PNG lives
at `public/img/social-card.png`.

Normal docs builds use the committed PNG and need none of the rendering tools.
To regenerate it, install the optional tools into a temporary directory and run
the renderer from `doc/`:

```sh
social_tools="$(mktemp -d)"
npm install --prefix "$social_tools" --no-save --package-lock=false \
  @resvg/resvg-js@2.6.2 sharp@0.35.6
NODE_PATH="$social_tools/node_modules" node brand/source/render-social-card.cjs
```

The renderer reads the SVG, rasterizes it at 3600 px wide with resvg, then uses
sharp to remove the alpha channel, resize to 1200 px wide and encode the opaque
PNG at compression level 9. Rendering writes only `public/img/social-card.png`.
