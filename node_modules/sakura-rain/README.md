# 🌸 sakura-rain

Cherry blossom petals that drift across any website. Tiny, no dependencies, works with plain JavaScript and React.

- **~4 KB gzipped**, zero dependencies
- Smooth `<canvas>` animation; petals tumble, sway and stir when you move the mouse
- Plain JavaScript, a `<script>` tag, or a React component
- Safe on the server (Next.js, Astro, Nuxt) and TypeScript types included
- Turns itself off for people who ask their device for reduced motion
- Use the built-in petals or **your own images** (your logo, your pet, anything)

> **Live demo:** _add your link here after you deploy `demo/` (GitHub Pages or Vercel)_

## Install

```bash
npm install sakura-rain
```

## Use it

### Plain JavaScript

```js
import { SakuraRain } from 'sakura-rain'

new SakuraRain()
```

That's it. Petals fall across the whole page, and clicks pass straight through them.

### React

```jsx
import { SakuraRain } from 'sakura-rain/react'

export default function App() {
  return (
    <>
      <SakuraRain count={80} />
      {/* the rest of your app */}
    </>
  )
}
```

`<SakuraRain />` renders nothing itself; it just manages the canvas. There is also a hook, `useSakuraRain(options)`, if you prefer.

**Next.js (App Router):** `sakura-rain/react` already includes `'use client'`, so you can drop `<SakuraRain />` straight into a server component's tree.

### No build step (script tag)

```html
<script src="https://unpkg.com/sakura-rain"></script>
<script>
  new SakuraRain({ count: 100 })
</script>
```

### Only in cherry blossom season

```js
import { SakuraRain, isSakuraSeason } from 'sakura-rain'

if (isSakuraSeason()) {
  new SakuraRain()
}
```

`isSakuraSeason()` is `true` in March and April. Months are counted from 0 like in JavaScript's `Date`, so `2` is March and `3` is April. Pass your own range if you like: `isSakuraSeason(new Date(), [9, 10])`.

## Make it yours

```js
new SakuraRain({
  count: 120,                      // more petals
  wind: 0.6,                       // blowing right
  speed: 0.8,                      // a little slower
  colors: ['#ffb7c9', '#ffffff'],  // your own palette
  size: [14, 30],                  // petal size range in px
})
```

Use your own pictures instead of petals:

```js
new SakuraRain({ images: ['/logo.png', '/my-cat.png'] })
```

Rain only inside one section instead of the whole page:

```js
new SakuraRain({ container: document.querySelector('#hero') })
```

## Options

| Option | Type | Default | What it does |
| --- | --- | --- | --- |
| `count` | `number` | `80` | Petals on screen at once |
| `speed` | `number` | `1` | Speed multiplier for fall, sway and spin. `0` freezes |
| `wind` | `number` | `0.2` | Sideways wind, `-1` (left) to `1` (right) |
| `size` | `[number, number]` | `[12, 26]` | Smallest and largest petal, in CSS pixels |
| `colors` | `string[]` | soft pinks | Colors for the built-in petals |
| `images` | `(string \| HTMLImageElement)[]` | `[]` | Your own images, used instead of petals |
| `opacity` | `[number, number]` | `[0.55, 0.95]` | Lowest and highest petal opacity |
| `zIndex` | `number` | `9999` | Stacking order of the canvas |
| `container` | `HTMLElement` | `document.body` | Where to rain. The body means the whole screen |
| `interactive` | `boolean` | `true` | Mouse or finger movement stirs the wind |
| `respectReducedMotion` | `boolean` | `true` | Stay off if the user asked for less motion |
| `autoStart` | `boolean` | `true` | Start right away, or wait for `.start()` |

## Methods

```js
const rain = new SakuraRain()

rain.stop()                    // hide the petals
rain.start()                   // bring them back
rain.update({ wind: -0.5 })    // change any option while it runs
rain.destroy()                 // remove the canvas and listeners for good

rain.isRunning                 // true / false
rain.petalCount                // how many petals are alive
```

In React, just change the props and the effect updates itself.

## Accessibility and performance

- The canvas is `aria-hidden` and has `pointer-events: none`, so it never gets in the way of screen readers, clicks or taps.
- If a visitor has "reduce motion" turned on in their system settings, no petals are shown (and they appear or disappear live if the setting changes). Set `respectReducedMotion: false` only if you really mean it.
- Petals are drawn once to small offscreen sprites and then stamped each frame, so even a few hundred stay smooth.
- Retina screens are supported; the canvas resolution is capped at 2× to keep things fast.

## Browser support

Any modern browser with `<canvas>` and `requestAnimationFrame` (Chrome, Edge, Firefox, Safari). Far-away petals use a light blur where the browser supports canvas filters and fall back to sharp petals elsewhere.

## Development

```bash
npm install
npm test          # unit tests
npm run build     # ESM + CJS + types + script-tag bundle in dist/
npm run check     # type-check, tests and build in one go
```

Open `demo/index.html` after a build to try everything with sliders.

## Releasing

1. `npm run check`
2. `npm publish --dry-run` and look at the file list. It should only contain `dist`, `README.md` and `LICENSE`.
3. Turn on two-factor authentication for your npm account, then `npm publish`.
4. Tag the release on GitHub, for example `git tag v0.1.0 && git push --tags`.

## License

MIT
