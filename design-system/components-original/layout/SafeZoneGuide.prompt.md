Dashed overlay marking the Reels/Stories safe area on a 1080x1920 canvas — drop it inside any `.reel-frame` while placing headlines, stat callouts or CTAs, then hide it before export.

```jsx
<div className="reel-frame">
  <div className="reel-safe-content">{/* headline, stat, CTA */}</div>
  <SafeZoneGuide />
</div>
```

`annotate` (default `true`) shows the pixel-margin labels. `chrome` (default `true`) shows faint ghost bands for the Reels UI the margins protect against — top account bar, bottom caption/username/audio strip, right-side like/comment/share/audio rail. Set both `false` for a bare dashed outline. The dashed boundary itself always renders; remove the component entirely once content placement is confirmed clear.

When the canvas is shrunk to fit a preview, pass the same factor as `scale` so the guide's lines and labels stay legible:

```jsx
<div style={{width:1080,height:1920,transform:`scale(${s})`,transformOrigin:'top left'}}>
  <SafeZoneGuide scale={s} />
</div>
```
