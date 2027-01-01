# Doodle Story Tales: instructions for agents

Channel: https://www.youtube.com/@DoodleStoryTalesOfficial

## Read before working

| Task | Read |
| --- | --- |
| Any film | `PLAYBOOK.md` (stages and gates; wins over older notes) |
| Topic, script, publishing | `GROWTH-RULES.md`, then `MASTER-PROMPT.md` for a new story, `CRAFT-CARD.md` for every script |
| Brand, voice, upload metadata | `CHANNEL.md` |
| Characters, sets, light, camera | `templates/style-bible/README.md` |
| Extra visual toolkits | `VISUAL-TOOLKITS.md` |
| Past preferences and defects | `PRODUCTION_MEMORY.md`, `FEEDBACK.md` |

## Code layout

- `engine/`: shared code. Change behaviour here, never in a per-film copy. It affects every film, so run `npm run check` and render stills of at least two films after a change.
- `films/<name>/`: one film. Import shared code from `../../engine/`.
- `templates/starter/`: copy this to start a film.
- Render: `node engine/render.mjs films/<name> [--stills --frames 0,60]`.

## Rules

- Follow the latest user instruction over any older document.
- Do not publish, upload or message anyone without the owner's yes.
- Keep delivered videos and original scripts unless a revision is requested.
- Every Short shows "DOODLE STORY TALES" in-world at least twice (shirt via `brandShirt()`, sign via `brandSign()` from `engine/brand.ts`), one of them in the middle third, each readable for 1.5 s or more.
- Record the review method actually used. Do not claim a model or check that did not run.
- Commit source and notes only. Never commit media, voice recordings or third-party study material (see `.gitignore`).
- Update `PRODUCTION_MEMORY.md` after meaningful feedback or a validated improvement.
