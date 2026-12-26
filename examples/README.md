# Examples from real runs

[`demo-shop`](demo-shop) is a small order API that is **broken on purpose**. Do not
use it for anything. Its two tests pass, which is the point.

On 26 December 2026 the project was given to fresh agents (Opus) that knew nothing
about how it was made. Each one read a skill file and got an ordinary request.
These are their answers:

| Request | Skill | Result |
|---|---|---|
| `/audit` | audit | [Ten confirmed problems](audit-report.md) |
| "Customers must be able to cancel their own order" | crew-chief | [Sign-off](crew-chief-signoff.md) |
| `/sprint` | sprint | [Overview](sprint-overview.md) |
| "I will continue in a new chat" | handoff | [Record and prompt](handoff-record.md) |

After the runs, all four skills were reworded where the agents reported something
unclear. The answers are from before those changes.
