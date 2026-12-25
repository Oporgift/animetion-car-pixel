---
name: explainer-reel
description: >-
  Use when the user wants a short vertical (9:16) educational explainer reel
  that teaches how something works (any topic: tech, finance, science, health,
  everyday systems) with a voice-over, an illustrated presenter and animated
  diagrams, built as code (Remotion) at 60 fps.
---
# Explainer reel (vertical, presenter + animated diagrams)

A 45-75 s, 1080x1920, 60 fps reel that answers one question a viewer already has ("why is X faster than Y?", "how does Z actually work?") by building one mental model on screen, step by step, while a voice explains it in plain language. The format was studied from a ~68 s reel that explains a small AI model; this skill keeps what makes it work and drops its subject. It is a set of principles and a toolkit, not a pipeline: mix, reorder and invent. Where a number is given it was measured on that reference (see references/reference-reel-anatomy.md) and is a starting point, not a rule.

If the user also wants a film for their own product (launch, promo), use the product-launch-film skill instead. If they hand you a reference clip to copy exactly, see section 8 (the clone loop).

## 1. What makes the format work

1. **A question or a surprising claim in the first 3 s, shown not told.** The reference opens on a physical image of the claim (a finger on a key, a stopwatch counting up) while the line says "the answer shows up before your finger leaves the button". A viewer should be able to say what the reel is about after 3 s on mute.
2. **One mental model.** Everything after the hook is one picture that gets richer: a stack of layers, a pipe, a queue, a ladder. Pick the picture first (section 2); every shot either builds it, zooms into it, or applies it.
3. **Analogies made visual, not narrated.** If the line says "like a post office sorting letters", the screen shows letters being sorted into trays, and the diagram then maps onto them. Use at most one or two analogies per reel, and return to them.
4. **Progressive build-up.** Diagrams are never shown finished. Parts spawn one at a time (about 0.05 s apart in the reference), labels fade in after the part lands, and the finished object is then used (lit up, zoomed into, compared). The viewer watches it get built, which is the explanation.
5. **One concrete scenario.** Abstract claims are followed within a few seconds by a specific, relatable case (a complaint about late shoes with two charges). The same case is reused for the question, the answer and the payoff, so the viewer tracks one example all the way through.
6. **A payoff with a number or a verdict, then the honest limit.** The reel lands the answer (a counter stopping, a stamp, a comparison chart) and then states what the thing cannot do. The limit line is what makes the rest credible.
7. **Never idle.** Something moves every frame (a slow camera drift at least), a new visual idea arrives every 2-4 s, and every cut hands an element to the next shot (see below).

### Pacing numbers measured on the reference (68.5 s, 17 shots)
| What | Measured |
|---|---|
| Shot length | 1.6-8.4 s; mean 4.0 s; most 2.2-5.6 s; the longest (8.4 s) is the busiest scene with many beats inside it |
| Narration | 227 words in 67 s = about 3.4 words/s averaged over the whole reel including pauses (fast, about 200 wpm). Pauses between sentences are 0.2-0.6 s of true silence. Slower than this if the topic is dense or the audience is non-native |
| Sentences | 17, mostly 2-5 s each; one idea per sentence, spoken in everyday words ("It can't chat or look things up, but for fast decisions, it's hard to beat free.") |
| Counters/tickers | ease-out over 1-1.7 s, mono digits, they end exactly when the line lands the point |
| Entrances | 0.25-0.4 s ease-out cubic; staggers of 0.04-0.05 s; at most one small overshoot (stamps, pops) |
| Camera | never static: slow push or drift on holds (about 1.00 to 1.04 scale over a shot), whips of 0.1-0.3 s with real motion blur between shots |
| Transitions | about 20 whips/zoom-blurs/wipes/hand-offs and one brightness-fall. No classic cross-dissolves |
| Captions | one word appears per spoken word, in sync; see below |
| Loudness | -14.1 LUFS integrated, -0.9 dBTP, LRA 1.9 on the reference (a loud social master) |

### Captions (the reading layer)
- Word-by-word, locked to the voice's word timings. Each new word fades and rises about 8 px over ~0.12 s. Earlier words in the phrase dim to ~45 %, the current word is bold white.
- Two lines max, centred, in the upper third (the lower third is for the presenter and the platform's UI).
- A handful of key words per sentence get an emphasis device (the reference used a blue selection box with two corner handles, drawn ~0.1 s after the word lands). Choose your own device, for example an underline stroke, a highlighter swipe or a colour fill, and use it for about one word in six, not more.
- The phrase clears as a block (fade ~0.15 s) at the sentence boundary, then the next one starts. Do not scroll.
- Captions never cover the thing being explained: if they must, move the diagram.

### Transforms, not dissolves
Every shot should become the next by carrying an object, a colour or a camera move across the cut: a chip that lifts slabs off a board and becomes the model stack; a page that shrinks into a flat card and flies out; a keyboard key that becomes the next desk. Write the hand-off in the storyboard (end shape of A = start shape of B). A hard cut on a beat is allowed; a crossfade of two layouts is not.

## 2. From topic to story

1. **Find the one question.** Write the sentence a curious friend would ask ("Why is a 5090 so much faster than a 5060 when both are 'a GPU'?"). If you need "and" in it, you have two reels.
2. **Find the one mental model** that answers it, in a single picture a 10-year-old could read. Test: can you describe it as "a [thing] where [parts] do [verb]"? ("A kitchen with 21,000 line cooks versus 3,800", "a motorway with more lanes".) The model must be true enough that the numbers on screen map onto it honestly. Say where the analogy breaks if it does.
3. **Find the concrete comparison.** Explainers land when two things sit side by side with the same scale: same axis, same unit, same moment. Choose the 2-4 numbers that carry the argument, not a spec sheet.
4. **Pick one scenario** (a person, a task, a place) and run it through the model start to finish.
5. **Outline 6-9 beats** (not shots yet): hook, model setup, build, scenario in, mechanism running, payoff number, breadth ("same trick for ..."), honest limit, CTA or sign-off. The reference's order: sensory hook, reveal, proof/source, why it is different, scenario, result, how to try it, honest catch, CTA.
6. **Write the script last-but-one, sound it out loud**: short sentences, everyday words, each sentence is a picture. Cut any sentence whose picture you cannot name. Then turn each sentence into one or two shots.

### Fact-checking rules (non-negotiable)
- Never invent specs, benchmarks, prices, dates, study results, quotes or statistics. Every number on screen has a source line in a claims table (value, unit, source URL or file, date read).
- Prefer primary sources (vendor spec pages, papers, official docs, regulator or central-bank data) over articles; confirm any figure from a second source when it carries the argument.
- Pin the date the figure was read; products and prices change. Put model names/versions on screen exactly as the source writes them.
- Label illustrative data on screen ("example", "illustrative") and in the notes. A schematic that is not to scale says so.
- Where sources disagree or you could not verify, say so in the notes and either soften the claim or leave it out. Never write "up to" figures as typical.
- Do not present predictions as facts, and do not give medical, legal or financial advice as a recommendation; explain how the mechanism works and point to a professional where relevant.

## 3. Visual vocabulary (a menu, mix and invent)
Choose per beat, with a reason. Do not use one device for the whole reel, and do not use all of them.

| Device | Use it when | Reference moves |
|---|---|---|
| **Isometric layer stack** | The thing has layers or stages (model layers, protocol stack, tax brackets, immune defences) | slabs spawn one by one from a source, labels with leader lines, top slab lights up, the stack multiplies into a tower |
| **Exploded view / cutaway** | The thing is a physical object whose insides matter (chip on a board, laptop edge, syringe, engine) | cross-section on a desk, parts slide apart, a highlighted part pulls out |
| **Flow / pipes / conveyor** | Something moves through steps (data, money, blood, packages) | tokens/chips emitted one by one, lines drawn with stroke animation, counters of passes |
| **Side-by-side at the same scale** | The argument is a comparison | two columns, same axis, bars or dots grow together; equal rows get a ring; differences get a connector |
| **Counter / stopwatch / ticker** | A speed, a size, a price, a growth rate | monospace digits, ease-out, ends on the beat; stacked result panels with progress bars |
| **Zoom into a component** | The answer is hidden in a small part | macro whip into a key, a pin, a cell; labels fade in at the end of the dive |
| **Scenario on a desk / room** | The case needs a human context | typed text with a caret, props that change state (second label slides over the box, phone wakes with two charges), tags with leader lines |
| **Real-UI mock** | The viewer will do something (search, paste, click) | a phone or browser frame, typed query, key bubbles, tap ripples, result card |
| **Typed code or JSON** | The mechanism is an interface | live typing, then highlight boxes on the parts that matter; edit one line live |
| **Chart on real numbers** | You have a measured comparison | dumbbell/dot plot, scatter with a trend line that draws left to right |
| **Stamp / verdict** | A decision lands | rubber-stamp slam (scale 1.6 to 1 with a 3-frame shake) |
| **Presenter cutaway** | A reaction or a pointing gesture helps | see section 4 |
| **Time-lapse / growth curve** | Slow things (compound interest, immune memory) | one curve drawn with a moving dot, a calendar rolling underneath |

Look: choose a mood that suits the topic and platform. The reference is dark 2.5D with mint and pink accents, because the original look wins when cloning. For original work, draft 2-3 directions (palette, type, device language), recommend one, and do not default to dark: light, paper-like or coloured grounds are fine and often read as less generic. Keep one accent colour used with intent.

## 4. Presenter
- The presenter is optional. In the reference a cut-out illustrated man sits in the bottom 25 % of the frame (about 40-45 % of the width), changes side at shot cuts, and gestures with the meaning of the line ("pick one" = two fingers; shrug on "can't"; thumbs up at the end), sometimes holding a small label card that matches the on-screen object.
- **Original character only.** Never recreate a real person's face or likeness, and never copy a creator's avatar. Create a new character: illustrated (SVG layers built in code), or AI-generated art that you lock with one style prompt and a reference sheet, or an AI-video loop keyed onto the scene. Give it a distinct silhouette (hair, glasses, clothing), a pose set of 6-10 poses (wave, point up, point side, shrug, hand on chest, open palm, two fingers, thumbs up, holding a card) and an idle loop (breathing, blink, head tilt).
- Pose swaps hide behind ~0.5-1 s of eased in-between motion; avoid one-frame pops. Keep the presenter out of the caption zone and never over the key diagram.
- Without a presenter: use a hand/finger prop (the reference's giant stylised finger), a cursor, or pointers drawn into the diagram; or let the captions and diagrams carry it. A voice with no face is fine; say so in the storyboard so the lower third is not left empty (put the caption shelf or a counter there).

## 5. Voice and audio
- **Voice-over**: natural, conversational and energetic, with emphasis on the caption key words and real variation in pace; not read from a script. Audition 3-4 voices on two lines, generate 2-3 takes per line, run each take through speech-to-text to catch misheard names (rephrase or respell until the name survives), and fit the timeline to the measured takes. The word-level timings of the final take (from forced alignment or STT) drive the captions and the animation cues. Say clearly if nobody has listened.
- **Music**: optional. The reference has none, only voice and SFX. If used, a quiet original bed, ducked under speech about 10-12 dB with ~10-frame ramps, different in timbre from the creator's last film. Check licences before using any library or voice (free tiers of some voice tools are non-commercial).
- **SFX**: only on on-screen events: whoosh at a whip (peaking on the move), click/tap on a key or tap, tick on a counter, pop on a number landing, thud on a stamp, soft typing under typed text. In the reference they are sparse and mostly under the voice, with strong hits on two or three reveals. Source from original synthesis or CC0/licensed packs and vary round-robins so repeats never sound like a loop.
- **Loudness**: for social vertical, master to about -14 LUFS integrated with true peak at or below -1 dBTP (the reference measured -14.1 LUFS / -0.9 dBFS). If the destination is a company site or a YouTube long-form, use -16 LUFS and -2 dBTP instead. Verify with an EBU R128 meter; report that it was checked by meters only until a person listens.
- Finish the picture before the sound.

## 6. Build notes (tool-agnostic where possible)
- The reference-style reel was built well in **Remotion** (React, every value a pure function of time). Pin all remotion packages to one exact version (no ^ or ~). Use **@remotion/three** for isometric stacks and towers (orthographic camera, instanced boxes, mirrored floor); Blender is optional for true 3D hero props and slower to iterate.
- 1080x1920, 60 fps. Motion blur on every move (sub-frame sampling, 8-10 samples, 180-degree shutter); render smooth full-frame backgrounds outside the blur wrapper to avoid 8-bit banding. Render static holds once.
- One component per shot, one frame-accurate timeline file, one global caption layer fed by the word-timing file, one shared presenter rig. Every on-screen string and number lives in a copy file with its source.
- Draw every UI, overlay and prop in code (SVG, CSS, DOM, three.js). Do not paste captured screenshots or cropped frames; they carry baked-in backgrounds and card edges that show up as ghost rectangles mid-move.
- Render PNG frames (never JPEG), encode once: H.264, yuv420p, crf 18, BT.709 tags written into the stream, +faststart; audio AAC 48 kHz.
- Fonts: choose open fonts with licences you can ship (a geometric sans for captions, a mono for data, a serif only for editorial pages). Mono digits should be tabular and, where the reference had slashed zeros, say so in the notes rather than fake it.
- Render on the strongest machine available; a full 60 fps render with motion blur took about 8 minutes at concurrency 8 on a laptop-class CPU for the reference, so a render is not the bottleneck, iteration discipline is.
- Long renders: run detached, resumable by frame range, write a STATUS file with the resume command.

## 7. Quality loop
1. **Storyboard stills first.** For each shot, make a key still (start, mid, end if it morphs) and review them as a strip before animating. Check each still alone: is there one idea, is text readable on a phone, is anything overlapping?
2. **Assemble an animatic** (captions + placeholder or real VO, simple moves) and check pacing against section 1 numbers.
3. **Animate, blur, then sound.**
4. **Audit after every render**: a 0.1 s contact sheet (200-300 frames), a DOM or pixel overlap check sampled through the whole film including mid-animation, a check for black/empty frames, and a duplicate-frame / frozen-frame count. Passing these does not make the film good; look at the stills critically and name the weakest 3 seconds.
5. **Iterate at least once** before showing anything, in a new folder (never overwrite a version the user has seen).
6. **Honest notes**: what was not verified, what is illustrative, what was not listened to, which numbers have which sources.

## 8. When a reference clip exists (clone or style-match)
This is the bake-off lesson. Two builds of the same reel got very different fidelity (mean pixel error against the original: 13.6 vs 35.0; timing offset within +-2 frames vs up to 8). The better one:
- was given one complete, self-contained prompt (inputs, goal, rules, method, outputs) and worked without questions;
- studied the reference first, made a matched still for every shot, then animated;
- **compared against the reference frame by frame after every pass** (per-shot mean pixel difference, contact sheets with the original above the replica, stills at fixed timestamps), fixed the worst shot first, and kept going until every shot was within about +-2 frames of the reference.
Use references/one-prompt-template.md to hand that whole job to a headless coding agent. Everything made from a third party's clip stays internal practice; for published work take only structure, pacing and motion from it, with your own script, art, voice and presenter.

## 9. Example topic sketches (illustrative only; verify every spec before use)
These show how the same toolkit gives different films. All figures are placeholders to be sourced.

**A. Why a 5090 is faster than a 5060 (hardware)**
Model: a kitchen with many cooks. 1) Hook: two identical-looking frames render, one finishes first (stopwatch race). 2) Cutaway of a graphics card, a die zooms out into a grid of cells. 3) Isometric block field: each block is a worker; the cheaper card has a small field, the better one many more (counter of core counts, sourced). 4) Pipes: memory bandwidth as lanes on a motorway, cars = data; the narrow road jams while cores wait. 5) Scenario: one game frame is split into tiles; tiles flow to workers; side-by-side clocks. 6) Payoff: the same scene at two frame times with a fair, sourced benchmark. 7) Honest limit: more cores do nothing if the game cannot use them (CPU limit, VRAM wall). 8) Sign-off.
Visual choices: cutaway, isometric field, pipes, side-by-side counters; light technical-drawing mood.

**B. ARM laptop chips vs x86 Windows chips (hardware)**
Model: two kinds of toolbox (few simple tools vs many specialised ones). 1) Hook: two laptops, one unplugged battery bar draining slower (time-lapse, labelled illustrative). 2) Instruction as sticky notes: a simple note vs a long compound note. 3) A conveyor decoding stage: x86 needs a decoder lane, ARM's notes are fixed width (diagram, source: architecture manuals). 4) Scenario: opening a spreadsheet and a video call; power draw bars. 5) The catch: software compatibility, shown as a translation booth (emulation) with a speed penalty. 6) Honest limit: chip design and process node matter more than the instruction set alone. 7) Sign-off.
Visual choices: conveyor, stack of layers, power bars; warm paper ground with one accent.

**C. How compound interest works (finance, no presenter)**
Model: a snowball rolling downhill. 1) Hook: two lines start the same and part ways (one counter, 30 years). 2) The snowball picks up snow in proportion to its size (simple growth curve drawn with a moving dot). 3) Same deposit, two start ages: bars side-by-side at the same scale. 4) The rule of thumb as an on-screen formula built piece by piece, with a worked example whose arithmetic is checked. 5) The catch: fees and inflation shave the curve (second line). 6) Honest limit: returns are not guaranteed; this is a mechanism, not advice. 7) Sign-off.
Visual choices: curve + counters + time-lapse calendar, no presenter, calm light ground.

**D. How a vaccine trains the immune system (health)**
Model: a wanted-poster training drill. 1) Hook: a lock and a key silhouette. 2) A harmless piece (the poster) enters a body cutaway. 3) Cells learn the shape: stack of defence layers, a memory cell is "saved" into a file drawer. 4) Real infection later: the drawer opens, response is faster (two curves, antibody level vs days, labelled schematic). 5) Boosters as a second training session. 6) Honest limit: types differ (mRNA, protein, live-attenuated) and the schematic is not to scale; refer to public-health sources for any claims. 7) Sign-off.
Visual choices: exploded cutaway, schematic curves, a presenter pointing at a cell; soft coloured ground.

## 10. Anti-slop list
- No purple glow, decorative gradients or glassmorphism for decoration; no emoji; no gratuitous checkmarks.
- No piles of pills and badges; no grids of identical cards; no stock-looking 3D blobs; no fake stats, logos or customers.
- Text must be clearly readable on a phone (key labels at least ~24 px at 1080 wide, darker or lighter than feels necessary, WCAG AA contrast on every surface).
- No overlaps, including mid-animation. If captions would sit on a diagram during a move, move the diagram or lift the caption shelf.
- No effect without a story reason: every big move should finish the sentence "this shows that ...".
- Do not reuse the previous film's look, voice, SFX recipes or presenter with new copy. Each reel gets its own mood.
- No claim without a source; no illustrative figure that is not labelled.
