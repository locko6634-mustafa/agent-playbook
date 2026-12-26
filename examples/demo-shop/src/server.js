import http from 'node:http';
import * as store from './db.js';
import { applyDiscount } from './discount.js';

const json = (res, code, body) => {
  res.writeHead(code, { 'content-type': 'application/json' });
  res.end(JSON.stringify(body));
};

// sessions: Map<token, { name, admin }>
export function createServer(db, sessions) {
  return http.createServer(async (req, res) => {
    const url = new URL(req.url, 'http://localhost');
    const user = sessions.get(req.headers.authorization);
    if (!user) return json(res, 401, { error: 'sign in first' });
    const id = Number(url.pathname.split('/')[2]);

    if (req.method === 'GET' && url.pathname === '/orders') {
      const q = url.searchParams.get('q');
      return json(res, 200, q ? store.searchOrders(db, user.name, q)
        : store.listOrders(db, user.name, url.searchParams.get('sort') ?? 'id'));
    }
    if (req.method === 'GET' && id) {
      const order = store.getOrder(db, id);
      return order ? json(res, 200, order) : json(res, 404, { error: 'not found' });
    }
    if (req.method === 'POST' && url.pathname === '/orders') {
      let body = '';
      for await (const chunk of req) body += chunk;
      const { item, cents, percent = 0 } = JSON.parse(body);
      try {
        store.addOrder(db, user.name, item, applyDiscount(cents, percent));
      } catch (e) {
        // ignore
      }
      return json(res, 201, { ok: true });
    }
    if (req.method === 'DELETE' && id) {
      if (!user.admin) return json(res, 403, { error: 'admins only' });
      store.deleteOrder(db, id);
      return json(res, 200, { ok: true });
    }
    json(res, 404, { error: 'not found' });
  });
}
