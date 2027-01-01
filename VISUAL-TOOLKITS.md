# Visual toolkits (added 2026-12-05)

Open-source video skills installed for all studios. Use them to make a film less flat. They do not replace the story, the facts or the publish gate in `GROWTH-RULES.md`.

| Skill | Source | Installed at | Pinned commit | Licence | What it gives |
|---|---|---|---|---|---|
| `lemo-opuscar` | github.com/lemomo-ai/lemo-opuscar | `~/lemo-opuscar` | 439b98a | Code MIT; docs CC BY-NC 4.0; films you make are yours, commercial included | 99 film styles in code, each with a STYLE.md |
| `pixelfx` | github.com/patch-gg/pixelfx | `~/video-skill-libs/pixelfx` | 5294518 | MIT | Pixel effects in code (fire, lightning, explosions, impacts), sprite sheet and MP4 export |
| `video-shotcraft` | github.com/Vincentwei1021/video-shotcraft | `~/video-skill-libs/video-shotcraft` | c358f0c | Apache-2.0 | Remotion shot recipe cards (card stacks, counters, typing, transitions), sound-effect sourcing |
| `anidoodle` | github.com/alexgreensh/anidoodle | `~/video-skill-libs/anidoodle` | 4ae27d2 | Apache-2.0 | Code-drawn films and stills in 32 styles (chalk, cut paper and more) |
| `brag` | github.com/latent-spaces/brag | `~/video-skill-libs/brag` | 0637943 | MIT | Launch video for a project or website (uses Hyperframes) |
| `huashu-art-motion` | github.com/alchaincyf/huashu-art-motion | `~/video-skill-libs/huashu-art-motion` | 9febcec | MIT | Art-style animation and explainer grammars; mostly Chinese |
| `manimce-best-practices`, `manim-composer` | github.com/adithya-s-k/manim_skill | `~/video-skill-libs/manim_skill` | cef0450 | MIT | Guidance for Manim formulas, graphs and diagrams (Manim 0.22.1 in `~/video-skill-libs/manim-venv`, Python 3.12) |

Skills are linked in `~/.claude/skills/` (every project) and in `Viral Reel Studio/.agents/skills/`.

## When to use which
- **A new look for a whole film:** `lemo-opuscar`. Read the style's `STYLE.md` before choosing.
- **One moment that needs force** (a crack, a blast, a spark): `pixelfx`, or borrow its timing for our 3D version. Pixel art clashes with the 3D look, so use it only when the whole shot is built for it. Find effects with `node tools/list.mjs <words>`, preview with `node tools/render.mjs <id>`.
- **An explainer graphic** (number, comparison, label build): a `video-shotcraft` shot card from `references/shots/`. It is written for product promos and mostly in Chinese; take the single card, not the promo workflow.

- **Hand-drawn films:** `anidoodle`. One medium per film.
- **A formula, graph or mechanism that needs exact motion:** Manim. LaTeX is not installed, so use `Text`, not `MathTex`, until the owner installs it.
- **`brag`:** for launching a project or app. It is outside the channel lane; do not use it for channel Shorts.
- **`huashu-art-motion`:** its own QA and delivery scripts are strict; follow them or take only a style card.

## Rules
1. Script and owner approval first, as before. These skills do not skip a gate.
2. One clear style per film. Do not mix three toolkits in one Short. Keep our recognisable marks (brand, voice, cast or a signature element) so films still look like ours.
3. A toolkit style used unchanged looks like everyone else's. Change palette, staging and timing, and check the "not a copy" gate.
4. Third-party fonts, music, footage and models keep their own licences. Check each demo's CREDITS; log what we use in the film folder.
5. Nothing is published, uploaded or posted by these skills without the owner's yes (`pixelfx` offers publishing to patch.gg: decline unless asked).
6. **Updates are manual.** The libraries are pinned. Do not pull, or run `lemo-opuscar`'s setup against another folder, without reviewing the changes first.
7. Packages are installed (2026-12-05). Voice and music tiers of `lemo-opuscar` are not; we use our own voice. LaTeX is not installed.

## How to run each (tested 2026-12-05)
| Toolkit | Command | Test result |
|---|---|---|
| `lemo-opuscar` | `cd ~/lemo-opuscar && node core/render/still.mjs <film folder> 1.5 --size 1080x1920 --out <dir>` (folder has an `index.html` exposing `DUR`, `render(t)`, `READY`) | Renderer worked on a plain test page; no library style tried |
| `anidoodle` | `E=~/video-skill-libs/anidoodle/skills/anidoodle/engine; node $E/tools/scaffold.mjs <dir> --film <name> --format 9x16 --duration 12`, link `$E/node_modules` into `<dir>`, then `node tools/still.mjs <name> --frame 30 --out out/look.png` | Scaffold still rendered, reproducible |
| `huashu-art-motion` | `~/video-skill-libs/huashu-venv/bin/python ~/video-skill-libs/huashu-art-motion/scripts/engine/render.py --spec <spec.json> --stills 1,3 --out <dir>` (use this Python in place of `uv run`) | Whiteboard example rendered (sample text is Chinese) |
| `video-shotcraft` | Copy the card's demo and `demos/_fixtures` into a Remotion project (`short-videos-clips` has Remotion) and register it | `needle-sweep-selftest` rendered |
| `pixelfx` | `cd ~/video-skill-libs/pixelfx && node tools/render.mjs <category>/<name>` | `fire/torch` rendered |
| Manim | `~/video-skill-libs/manim-venv/bin/manim -qh <file.py> <Scene>` | Test frame rendered |
| `brag` | `/brag` inside a project; renders with Hyperframes (`Viral Reel Studio/node_modules/.bin/hyperframes`) | Hyperframes rendered a blank project; `/brag` itself not run |

All tests were single frames or a blank clip. No film, sound mix or full-length render has been made with any of them.

`hyperframes init` also installs six skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`) into `~/.claude/skills` and `~/.agents/skills`. The test did this on 2026-12-05.
