# Independent technical check of the sequence diagrams

**Sequence 04 passed the targeted rechecks.** The inventory SHA-256 was `c6adb925be0293d54d0e6686df66291c28ffbaaca5a2e155f2fb8f7ef04ff1f2`. The four checked chapter files matched the ZIP and inventory.

I used Playwright 1.62.0 with headless Chromium 156.0.8078.79 on Linux, serving candidate HTML through a locally intercepted loopback origin. I consulted the current personal programming tutorial guidance and the repository’s edition rules. Physical phones, Windows, other browser engines, direct file access and human editorial review remain separate.

## Repairs and rechecks

In sequence 02 the moving point ran 12 SVG units below every two-participant arrow. A paused point could move to a different row after a layout change. All three Introduction diagrams displayed “1 items.” Sequence 03 corrected these problems. In sequence 04 the point again stayed centered through layout switches on Introduction steps 7, 15 and 19 and at step 2 in all three two-participant diagrams.

I reproduced two history defects in sequence 03 at 1400 × 900 with reduced motion.

1. Choose Side by side in the Introduction, follow Next to JSON-RPC, reload, follow Next to MCP, select Auto and go Back. Four of six trials showed Side by side after 500 ms despite Auto in storage.
2. Open JSON-RPC, select Side by side, step 4 and 2× speed. Follow Next to MCP, select Auto, go Back and wait 600 ms. All three trials restored step 4 in the controls while the row, caption and accessible slider text said step 1.

Sequence 04 passed all nine repeats. I also used Back twice from MCP to the Introduction and Forward twice to MCP for each layout. All 12 traversals retained the chosen layout across the diagrams. The controls and highlighted rows consistently restarted at step 1.

## Broader checks on sequence 03

The inventory SHA-256 was `3d40209304ce1f3e849f8313f0346da9a45dcaee0a747ed371377feb583852a3`. Concurrent loads exceeded an initial five-second timeout. Staggered checks with a 45-second bound completed.

- Both readers agreed on 13 diagrams and 102 steps at four phases each. I checked directions, interruptions, progress, operations and adjacent explanations. The phone phase label matched all 408 samples. Full history and continuation by response ID yielded identical inputs of five and eight items.
- Five JSON-RPC steps played in about 12.5 seconds at 2×. Pause, replay, speed changes, keyboard seeking, reduced motion and focus return worked. Layout persisted across Next links, reloads and tabs. Links also carried the layout when storage was blocked.
- Emulated touch covered selection, zoom, panning, Fit, rotation and both pinch modes. Text reached 300% at 320 pixels. The 20-step overview compresses labels on a phone. Zoom and the text readout support closer inspection.
- Both readers showed all 102 steps without scripts. A4 output included every step heading in all ten separate chapters with scripts enabled and disabled.
