Duotone treatment for any photograph placed in a reel — use it for every user-supplied image; never hand-roll the blend-mode stack.

```jsx
<DuotoneImage src="./press-photo.jpg" style={{width: 1080, height: 720}} />
```

Defaults map the image onto `--ink` → `--paper-mid` with print grain on top. Override `shadow`/`highlight` to tint the ramp toward a reel's accent (e.g. `shadow="var(--red-900)"` on a loss-led story). Raise `contrast` for flat press photos, lower it for already high-contrast portraits. `grain={false}` when the image sits behind a caption plate. Square corners are the editorial default — pass `radius` only for inset cards.
