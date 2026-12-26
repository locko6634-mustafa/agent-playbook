# crew-chief: add a feature

**The request:** "Customers must be able to cancel their own order within 24 hours
of ordering (admins any time). Cancelled orders stay in the database and are marked,
they no longer show up in the normal order list. Add tests. Only this feature, leave
other things as they are."

**What happened:** the project is tiny, so the agent built the feature alone. The
change touches permissions and data, so one independent inspector checked it. It found
no error in the change and three serious problems that were already there. They were
reported, not quietly "fixed". This is the message the user got:

---

Customers can now cancel their own order within 24 hours of placing it, and admins can cancel any order at any time. All 8 tests pass (6 new), and nothing is committed.

**How it works**
- The new call is `POST /orders/:id/cancel`.
- A cancelled order stays in the database with its cancellation time in `cancelled_at`. It no longer shows up in the order list or in search, for admins too.
- Refusals:
  - too late: 403
  - someone else's order, or one that doesn't exist: 404
  - already cancelled: 409
- The changes are in `src/db.js` and `src/server.js`, with tests in `test/cancel.test.js`.

**Before you release: existing orders**
- The database never stored when an order was placed. New orders now get a time, and existing databases get the two new columns when they are opened.
- Orders placed before the update have no known time, so only an admin can cancel them. This includes orders placed in the last few hours before release.

**What I checked**
- I read the whole diff and ran the tests, which call a real local server. A separate agent also inspected the change. It found no errors, and its one warning is the existing-orders limit above.
- Not tested: Node 22 (I ran 24.18), a copy of your real database, and two processes opening an old database for the first time at the same moment.

**Problems that were already there**

I left these alone because you asked for only this feature. I reproduced all four, and the first two expose customer data:
1. `GET /orders/:id` shows any signed-in customer someone else's order, which breaks the rule in your `CLAUDE.md`.
2. The search text goes straight into the SQL. A crafted search returns every customer's orders, including cancelled ones.
3. Invalid JSON sent to `POST /orders` crashes the server.
4. `POST /orders` answers "ok" even when the order wasn't saved, for example when `item` is missing.

I'd fix the first two next.
