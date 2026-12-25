<div align="center">
  <h1>explainer-reel</h1>
  <p><strong>Turn "how does that actually work?" into a vertical explainer reel: one question, one mental model, built on screen step by step.</strong></p>
  <p>An agent skill (<code>SKILL.md</code>) for 45–75 s, 1080×1920 @ 60 fps reels with a voice-over, word-synced captions,<br>animated diagrams and an optional original illustrated presenter, built as code in Remotion.</p>
  <p>
    <img src="https://img.shields.io/badge/Format-9:16_1080x1920-FB923C?style=flat-square" alt="Format: 9:16 1080x1920">
    <img src="https://img.shields.io/badge/Frame_rate-60fps-38BDF8?style=flat-square" alt="Frame rate: 60 fps">
    <img src="https://img.shields.io/badge/Built_with-Remotion-111827?style=flat-square" alt="Built with Remotion">
    <img src="https://img.shields.io/badge/License-MIT-10B981?style=flat-square" alt="License: MIT">
  </p>
  <p>
    <a href="#install"><strong>Install</strong></a> ·
    <a href="#how-a-reel-comes-together">Workflow</a> ·
    <a href="#whats-inside">What's inside</a> ·
    <a href="#example-topics">Example topics</a> ·
    <a href="#related-skills">Related skills</a>
  </p>
</div>

<br>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/storyboard-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/storyboard-light.svg">
    <img alt="Storyboard strip of four vertical frames: a question hook with a stopwatch, one mental model built up as a stack of layers, a side-by-side scenario at the same scale, and a payoff followed by the honest limit" src="assets/storyboard-light.svg" width="840">
  </picture>
</div>

<br>

> [!NOTE]
> **Principles and a toolkit, not a fixed pipeline.** The skill explains *why* this kind of reel works (a question in the first 3 s, one mental model that gets richer, analogies shown rather than narrated, one concrete scenario reused throughout, a payoff and then the honest limit) and offers a menu of visual devices to mix, reorder or replace. Topics can be anything: hardware, chips, finance, biology, everyday systems.

---

## How a reel comes together

| 1 · Question &amp; model | 2 · Story &amp; facts | 3 · Storyboard stills | 4 · Animate &amp; sound |
| :--- | :--- | :--- | :--- |
| Find the one question a curious viewer would ask, and the one picture ("a kitchen with 21,000 line cooks") that answers it. | Outline 6–9 beats, pick one scenario, write short sentences that are each a picture, and log every number in a sourced claims table. | Make start/mid/end key stills per shot and review them as a strip before any animation. | 60 fps with motion blur, shots that transform into each other, captions locked to word timings, SFX only on on-screen events. |

---

## Install

Install with the skills CLI (Claude Code, Codex, Cursor, Antigravity and others):

```bash
npx skills add KJ-AIML/explainer-reel
```

<details>
<summary><strong>Manual clone paths (Claude Code, Codex, Cursor, or any chat app)</strong></summary>

Keep `references/` next to `SKILL.md` so the agent can load them on demand.

**Claude Code**
```bash
# Global (all projects)
git clone https://github.com/KJ-AIML/explainer-reel ~/.claude/skills/explainer-reel

# Single project
git clone https://github.com/KJ-AIML/explainer-reel .claude/skills/explainer-reel
```

**Codex and other Agent Skills tools**
```bash
git clone https://github.com/KJ-AIML/explainer-reel ~/.agents/skills/explainer-reel
```
*(Or place the folder wherever your setup reads skills from, or reference `SKILL.md` from `AGENTS.md`.)*

**Cursor**
```bash
git clone https://github.com/KJ-AIML/explainer-reel .cursor/skills/explainer-reel
```

**Any other model or chat app:** paste [`SKILL.md`](./SKILL.md) and the reference files you need at the start of the conversation.

</details>

### What you can ask

```text
Use the explainer-reel skill. Make a 60 s vertical reel on why an RTX 5090 is so much faster than a 5060.
```

- *"Explain the difference between ARM laptop chips and x86 Windows chips as a vertical explainer."*
- *"Make a reel on how compound interest works, no presenter."*
- *"Here's a reference reel to study for practice; match its structure and timing."* (see the clone loop in section 8)

---

## What's inside

| File | Role |
| :--- | :--- |
| [`SKILL.md`](./SKILL.md) | What makes the format work (with measured pacing numbers), topic-to-story method, fact-checking rules, 13-device visual menu, presenter, voice and audio, build notes, quality loop, clone loop, example topics, anti-slop list |
| [`references/reference-reel-anatomy.md`](./references/reference-reel-anatomy.md) | Generalised beat map, shot lengths, presenter schedule, caption system and audio anatomy of the ~68 s study reel |
| [`references/one-prompt-template.md`](./references/one-prompt-template.md) | One self-contained prompt that hands a whole build (or a practice clone) to a headless coding agent, including the compare-after-every-pass loop |

---

## Example topics

Section 9 of [`SKILL.md`](./SKILL.md) sketches four reels from the same toolkit:

| Topic | Mental model | Mood |
| :--- | :--- | :--- |
| Why a 5090 is faster than a 5060 | A kitchen with many line cooks | Light technical drawing |
| ARM laptop chips vs x86 Windows chips | Two kinds of toolbox | Warm paper, one accent |
| How compound interest works | A snowball rolling downhill | Calm light ground, no presenter |
| How a vaccine trains the immune system | A wanted-poster training drill | Soft coloured ground |

These are outlines only. Every spec, benchmark or figure has to be verified and sourced before it goes on screen.

---

## Honest scope

- The pacing numbers come from studying one ~68 s reference reel and are starting points, not rules. No frames, audio or other material from that reel are in this repository.
- A presenter must be an original character, never a recreation of a real person. Clones of someone else's clip stay internal practice.
- Loudness is checked by meters; the skill asks the agent to say when nobody has listened to the audio yet.

## Related skills

- [`product-launch-film`](https://github.com/KJ-AIML/product-launch-film) — 16:9 launch, promo and demo films for your own software product.
- [`explainer-video-director`](https://github.com/KJ-AIML/explainer-video-director) — direction-only skill for 30 s pixel-art "how it works" videos.

## License

[MIT](./LICENSE)
