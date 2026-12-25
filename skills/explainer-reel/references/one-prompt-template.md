# One-prompt template: hand a whole explainer-reel build to a headless coding agent

Use this when you have a reference clip to match (practice clone or structure study) or when you want an agent to build a new reel autonomously from a story you already approved. Fill the {{PLACEHOLDERS}}, save it as PROMPT.md in an empty working folder with the inputs, and start the agent with: "Read PROMPT.md and do the whole job end to end without asking questions. Final outputs go in out/final/."

Run it headless with permission prompts off only inside a throwaway working folder, and never give the agent API keys or access outside that folder. A run of this size took the winning agent about 70 minutes and substantial usage; budget for it.

--- PROMPT START ---

# Build {{A 1:1 replica of | a new}} vertical explainer reel: {{TITLE}}

You are an autonomous AI coding agent. Do the whole job end to end **without asking questions**. Make sensible decisions yourself and write them down. All paths are relative to this folder (the working directory).

## Inputs (already here)
- {{orig.mp4: the reference reel, WxH, fps, duration, frame count, one-line description of the look}} (omit for a new reel)
- vo/vo_timeline.wav: **the voice-over you must use**, {{placed on the reference's timeline, duration}}. Do not generate any other voice.
- vo/words.json: word timings as [word, start_s, end_s, sentence_index]. List any known alignment glitches and how to treat them.
- vo/segs.json: the script sentences.
- {{ref/transcript.*: transcript and word timings of the reference voice}}
- {{story/: approved storyboard stills, script, claims table with sources}} (for a new reel)

## Goal
{{Make an exact replica of orig.mp4 for internal practice only, never posted. Match shots, timing to the frame, layouts, colours (sampled as hex), fonts (nearest open font), caption style, motion, easing, transitions and SFX placement.}} | {{Make the approved story into a reel that follows the storyboard stills, with the beats, numbers and sources in the claims table.}}
Output {{1080x1920}} at {{60}} fps, {{duration}} ({{frames}} frames). {{The reference's look wins: it is dark/light.}}

### Decisions already made for you
- Presenter: create a NEW original character (layered SVG or code art, pose set of 6-10 poses plus an idle loop). Do not trace or copy any real person's face or likeness.
- Props and UI: draw everything in code (SVG/CSS/DOM/three.js). **Never paste cropped screenshots or frames from any reference into the output.** Every pixel is drawn by you.
- Audio: use the provided VO only. Add original or CC0 SFX (you may synthesise them) on on-screen events. {{No music, because the reference has none.}} Master to **{{-14 LUFS, true peak <= -1 dBTP}}**.
- Facts: {{use only the numbers in story/claims.csv; do not add any specification, price or statistic that is not in it}}.

## Toolchain rules
- Remotion pinned to exactly {{VERSION}} for remotion and every @remotion/* package (no ^ or ~). @remotion/three for 3D or isometric parts. Blender only if installed and clearly better.
- Project in replica/ (or build/): one component per shot, one frame-accurate timeline at the target fps, one caption layer, one presenter rig.
- Motion blur on every move (8-16 samples, 180-degree shutter). Smooth as an After Effects original, never choppy. Render smooth full-frame backgrounds outside the blur wrapper.
- No lazy cross-dissolves. Each shot hands an element to the next (whip, scale push, mask, blur).
- Render PNG frames, then encode H.264 yuv420p crf 18, BT.709 tags in the stream, +faststart, AAC 48 kHz.

## Method (follow in order)
1. **Study first.** Probe the reference; detect cuts; extract every frame at cuts and transitions plus 0.1 s contact sheets for the whole clip. Write study/shots.md: per shot start/end timecode and frame, on-screen content, every moving element and how (easing, direction, scale, blur, camera), the hand-off to the next shot, verbatim text, sampled hex colours, font guesses. Describe the caption system too.
2. **Stills before animation.** For each shot render a key-frame still and save compare/shotNN.png with the reference on the left and yours on the right. Iterate until layout, colour and type match, only then animate.
3. **Animate.** Study the frames at every transition and match the motion frame by frame. Measure the opening shots' proportions from the reference and overlay-check them.
4. **Captions** from the word-timing file, in the reference's style.
5. **Sound last**, once the picture is final. Verify with ffmpeg -af ebur128=peak=true.
6. **Compare after every pass.** After each full render, compute the per-shot mean absolute pixel difference against the reference (downscale both, same timestamps), the best time offset per shot in frames (target within +-2), the correlation of the frame-to-frame motion profile, the count of sudden jumps the reference does not have, and frozen frames. Make 0.1 s contact sheets with the reference above your render. Fix the worst shot first, re-render, compare again. Stop only when every shot is within about 2 frames and no shot stands out as worst by a wide margin.
7. **Audit.** Overlap, cropped text, empty or black frames, readability at phone size, no overlaps mid-animation. Passing checks does not mean it is good: judge side by side.
8. **Critique and fix.** At least one full fix pass on the weakest shots. Never overwrite a finished version: keep out/final/v1/, v2/ and so on.

## Final outputs (in out/final/)
- replica.mp4 (best version, also kept in its vN/ folder)
- side-by-side.mp4 (reference left, yours right, your audio) {{if a reference exists}}
- compare/: stills at the same moments in both (left reference, right yours) at {{six fixed timestamps}} plus one per shot
- REPORT.md with ffprobe and ebur128 numbers, toolchain, time taken, per-shot list of remaining differences, what you could not match, what you did not verify

## Rules
- The reference and everything made from it are internal. Never upload, post or share anything over the network. Only npm and pip installs are allowed.
- No API keys, no paid services. Do not modify files outside this folder.
- Work until the final outputs exist. If something fails, fix it or pick another approach. Do not stop to ask.

--- PROMPT END ---

## Why this prompt shape worked
- It states the decisions that would otherwise become questions (presenter, VO, props, loudness, look), so the agent never stalls.
- The compare-after-every-pass step is concrete and numeric, so the agent has a stopping rule instead of "looks close".
- Inputs are measured and listed (timings, glitches), so nothing has to be rediscovered.
- It forbids pasting reference pixels, which prevents the baked-in-background artefacts.
- Give it only the inputs, not an earlier attempt's code or notes, when you want a fair comparison.
