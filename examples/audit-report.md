# Audit of demo-shop

The answer to `/audit`, unchanged. Two scanners and one independent verifier
worked on it. The verifier saw only the claims, not the reasoning behind them.

What it did *not* report matters too. `listOrders` puts a column name straight into
the SQL, which looks like an injection. The name comes from a fixed list, so it is
safe, and the audit left it alone.

One slip: findings 4 and 5 need a sign-in, so by the skill's own scale they are `high`,
not `critical`.

---

## Audit: demo-shop, 2026-12-26

| # | Severity | Finding | Evidence (file:line) | Suggested fix | Owner |
|---|---|---|---|---|---|
| 1 | critical | Any signed-in customer can read any other customer's order. As `ada`, `GET /orders/2` returned bob's order. IDs are sequential, so all orders can be listed one by one. | `src/server.js:23-25`, `src/db.js:21-23` | Return the order only if it belongs to the user, otherwise 404. Decide whether admins may see all orders. | Agent |
| 2 | critical | SQL injection in the search. A crafted `?q=` returned every customer's orders. A search containing a single apostrophe (such as `o'brien`) stops the server. | `src/db.js:18`, called from `src/server.js:20` | Bind the search text as a parameter: `item LIKE ?`. | Agent |
| 3 | critical | One request without a token stops the server. `GET //` throws "Invalid URL" before the sign-in check, and nothing catches it. | `src/server.js:12-13` | Put one try/catch around the whole handler; answer 400 for a bad URL. | Agent |
| 4 | critical | A bad order request from a signed-in user stops the server: invalid JSON, an empty body, the body `null`, or a connection dropped mid-upload. The last one can happen by accident. | `src/server.js:29-30` | Read and parse the body inside error handling; answer 400 for invalid input. | Agent |
| 5 | critical | A customer can store an order that stops the server when it is read. `cents: 1e17` is accepted with 201, and the next `GET /orders` by that customer ends the process. With a file database this would probably repeat after every restart (not run). | `src/db.js:25-28`, fails at `src/db.js:14` and `:22` | Accept only safe integers from 0 up to a sensible maximum. | Agent |
| 6 | high | Failed orders are reported as created. The error is swallowed and the client gets 201 `{ ok: true }`, although nothing was saved. | `src/server.js:31-36` | Send 201 only after a successful insert; answer 400 for invalid input, log and answer 500 for the rest. | Agent |
| 7 | high | Customers set their own price and discount. Orders at 0 and at -5000 cents were accepted and stored. | `src/server.js:30-32`, `src/discount.js:2-4` | Take price and discount from the server side; at minimum allow only 0-100 percent and no negative price. | Agent |
| 8 | high | An order request has no size limit. A 100 MB body was accepted, and a 560 MB body stopped the server. A sign-in is needed. | `src/server.js:28-29` | Count bytes while reading and answer 413 above a small limit such as 16 KB. | Agent |
| 9 | medium | Prices are not always whole cents. 999 cents with 10 percent off is stored as 899.1, which breaks the project's own rule. The column also accepts text when `addOrder` is called directly. | `src/discount.js:3`, `src/db.js:6` | Round once in `applyDiscount`; make the table `STRICT` (an existing database file needs a migration). | Agent |
| 10 | low | Order routes ignore the first part of the path. An admin's `DELETE /anything/2` really deletes order 2. Customers still get 403. | `src/server.js:16`, `:23`, `:38` | Match `/orders/<number>` exactly. | Agent |

Dropped: 0 claims (the verifier confirmed all ten)

Summary: Do not release this yet. Customers can see each other's orders in two ways, and four separate requests can stop the server, one of them without signing in. A single try/catch around the handler stops the crashes in 2 to 5, but the order check, the search query and the input checks each need their own fix. The two existing tests pass and cover none of these problems.

Tested on Node 24.18.0 with an in-memory database. Node 22, which the project names, was not tested.

---

Findings 1, 2, 3 and 5 were then reproduced separately, with the same results.
