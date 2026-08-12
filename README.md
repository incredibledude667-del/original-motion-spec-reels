# Original motion-design spec portfolio

Two short, deterministic portfolio clips built from original geometry,
typography, animation, and synthesized audio. They are self-directed spec work,
not client work.

## Exports

- `original-logo-reel.mp4` — 1280×720, 9.2 seconds, five original abstract marks.
- `fictional-vertical-social-ad.mp4` — 720×1280, 8.4 seconds, fictional product.

Both clips label themselves as spec work and avoid client names, third-party
logos, copyrighted music, endorsements, and product-performance claims.

## Rebuild

```bash
python3 build_motion_portfolio.py
```

Requires Python, Pillow, and FFmpeg. The build exports H.264/AAC MP4 files with
`yuv420p` video and `faststart` enabled for browser playback.
