# handoff: continue in a new chat

**The request:** "I will continue in a new chat, hand this off. Next I want to finish
search and then start the admin page."

First the agent saved the state in `HANDOFF.md`:

```
## Finish search, then start the admin page, 2026-12-26
Done: Added a test for `searchOrders` in `test/shop.test.js` (partial match, own orders only, no match). `npm test`: 3 of 3 pass. Not committed; the last commit is 400fca6.
Left:
1. Fix `searchOrders` in `src/db.js`. The search text is pasted into the SQL, so `' OR 1=1 --` returns other customers' orders and `men's` causes a syntax error. Both were reproduced. Use a bound parameter and add a test for each case.
2. Fix `GET /orders/:id` in `src/server.js`. It returns any customer's order to any signed-in user (reproduced: 200), which breaks the rule in `CLAUDE.md`.
3. Start the admin page.
Open decisions: What the admin page should show and do; the project notes do not say. Whether item 2 is fixed before the admin page (suggested: yes).
Not verified: Search through the HTTP route (`GET /orders?q=`) has no test. A search for `%` returns all of the customer's own orders; whether that is acceptable was not decided.
Next step: Change `searchOrders` to a bound parameter and add tests for `' OR 1=1 --` and `men's`.
```

Then it wrote the prompt for the new session. Two lines are enough, because the rest
is in the file:

```
Continue finishing search, then start the admin page: read HANDOFF.md first.
Next: make searchOrders safe against SQL injection and add tests for it.
```
