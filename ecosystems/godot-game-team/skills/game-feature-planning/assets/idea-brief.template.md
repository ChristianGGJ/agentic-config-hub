---
name: "idea-brief-template"
version: "1.0.0"
description: "Intake form the human fills in before planning starts; the planner runs the coverage checker over it."
type: "asset"
---

# Idea brief - <project or feature name>

TEMPLATE: fill in what you know and leave the rest blank. **Blank is useful**: the planner runs
`scope_coverage_checker.py` over this file and asks about the gaps instead of guessing. Do not invent
answers to look complete.

## The idea in three sentences

> (What is it? What does the player do? Why is it worth playing?)

## The moment that must feel right

> (The one interaction that has to be perfect: the jump, the parry, the card draw. Everything else
> serves this.)

## Must-haves for the first playable version

- 
- 
- 

## Explicitly NOT in the first version

> (This section is as valuable as the one above. What is deferred, and what is never happening?)

- 
- 

## Target and constraints

| Question | Your answer |
|----------|-------------|
| Platforms | (Windows only? Also Linux/macOS/web?) |
| Reference hardware | (The machine it must run well on) |
| Frame-rate expectation | (60 FPS? 30 acceptable?) |
| Input | (Keyboard only? Gamepad? Both?) |
| Art style and source | (Pixel art you draw? Purchased packs? Placeholder for now?) |
| Audio scope | (Full soundtrack? A few SFX? Placeholder?) |
| Save model | (Slots? One continuous save? Nothing to save yet?) |
| Content volume at the worst moment | (Max enemies / projectiles / props on screen) |
| Deadline or event | (A jam, a demo, a date - or none) |
| Team | (Just you? Others? Which parts do you want to keep doing yourself?) |

## Accessibility and comfort

| Question | Your answer |
|----------|-------------|
| Screen shake / flashing toggle needed? | |
| Full key rebinding needed? | |
| Colour-blind considerations? | |
| Subtitles or text scaling? | |

## Things you have already decided (and do not want re-litigated)

- 

## Things you are unsure about and want advice on

- 

## Anything that already exists

| Item | Where |
|------|-------|
| Prototype or repo | |
| Design notes | |
| Art or audio assets | |
| Reference games | |

---

**Next step:** the planner runs

```bash
python scope_coverage_checker.py idea-brief.md
```

and comes back with at most five questions about the domains this brief does not cover. After at most
three rounds, it produces `PLAN.md` for your approval at the HUMAN GATE - and no specs exist until you
approve it.
