# Lean workflow for one-video edit agents (credit saver)

Goal: the same result as before (HyperFrames graphics, distinct theme, clean centre, faces clear, safe zone,
no prices), with far fewer tool calls and tokens. Target: about 25–35 tool calls per video.

## Already prepared for you (do not redo)
`<work>/master1080.mp4`, `<work>/proxy.mp4`, `<work>/transcript.json` (Whisper medium, ms, word timestamps),
`<work>/words.txt` (compact word list), `<work>/segments.txt`, `<work>/sheet.jpg` (1 frame / 2s).
If any is missing: `tools/prep.sh <src> <work>`.

## Steps
1. Read the batch brief + `PROMPT_EDIT_VIDEO_TIKTOK.md` once. Read `<work>/segments.txt` and look at
   `<work>/sheet.jpg` once. Read `words.txt` only around the lines you cut.
2. Copy the nearest sibling/template project: `cp -r projects/<base> projects/<name>` then remove its
   `comp/node_modules` link issues by `npm install --prefix projects/<name>/comp` (one call).
   Reuse its edit.py / check.py / sfx.py as they are; change only data (cuts, captions, labels, head boxes,
   theme tokens) and the CSS/theme block of `comp/index.html` + `cover/index.html`. Do not rewrite the engine.
3. Decide the cuts from the transcript in ONE pass (no model comparisons, no chunk re-transcribing unless the
   hook or CTA word is truly unclear: then one targeted re-run with `large-v3` on that range only).
4. Head boxes: one detection pass with the template's method; don't hand-tune repeatedly.
5. Render ONE full preview. Run `check.py` + `tools/sheet.sh preview.mp4 sheet.jpg` and look once.
   At most ONE graphics-only fix render. `tools/retx.sh preview.mp4` once (clipped words, price words).
6. Cover snapshot once (+ one fix max). Write CAPTION.md and a short EDIT_PLAN.md (tables are fine, no essays).
7. Delete clips/base/hf intermediates.

## Token hygiene
- Don't cat whole large files (edit.py, index.html, transcripts): grep / sed -n the lines you change.
- Prefer one Bash call that does several steps over many small calls.
- Look at images only when a decision depends on it (sheet once, check sheet once, cover once).
- Final report under 120 words: paths, duration before→after, hook, look, what was cut, uncertain words.
