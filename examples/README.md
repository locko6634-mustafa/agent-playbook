# Examples from real runs

[`demo-shop`](demo-shop) is a small order API that is **broken on purpose**. Do not
use it for anything. Its two tests pass, which is the point.

Fresh agents (Opus) that knew nothing about how a project was made each read a skill file
and got an ordinary request. These are their answers:

| Request | Skill | Date | Result |
|---|---|---|---|
| `/audit` | audit | 26 December 2026 | [Ten confirmed problems](audit-report.md) |
| "Customers must be able to cancel their own order" | crew-chief | 26 December 2026 | [Sign-off](crew-chief-signoff.md) |
| "Prices have to be whole cents. Please fix that." | finish-line | 29 December 2026 | [Two reports](finish-line-report.md) |
| `/sprint` | sprint | 26 December 2026 | [Overview](sprint-overview.md) |
| "I will continue in a new chat" | handoff | 26 December 2026 | [Record and prompt](handoff-record.md) |
| "What is waiting for me?" | manager | 29 December 2026 | [Two answers](manager-questions.md) |
| "Check the audio before I publish the video" | sound-check | 29 December 2026 | [Measured report](sound-check-report.md) |
| "I need a short wooden door knock" | sound-finder | 29 December 2026 | [One choice](sound-finder-choice.md) |

**How to read them**

- The agents were told to read the skill file. The runs show what a skill does once it is
  loaded, not whether it loads by itself.
- Their sessions also contained my own global rules, which ask for similar habits. There was
  no run without a skill to compare with, so nothing here says how much a skill adds.
- After each run the skill was reworded where the agent reported something unclear. The
  answers are from before those changes.
