import { DatabaseSync } from 'node:sqlite';

export function openDb(file = ':memory:') {
  const db = new DatabaseSync(file);
  db.exec(`CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, customer TEXT NOT NULL, item TEXT NOT NULL, cents INTEGER NOT NULL)`);
  return db;
}

const SORTABLE = new Set(['id', 'item', 'cents']);

export function listOrders(db, customer, sort = 'id') {
  const column = SORTABLE.has(sort) ? sort : 'id';
  return db.prepare(`SELECT * FROM orders WHERE customer = ? ORDER BY ${column}`).all(customer);
}

export function searchOrders(db, customer, text) {
  return db.prepare(`SELECT * FROM orders WHERE customer = ? AND item LIKE '%${text}%'`).all(customer);
}

export function getOrder(db, id) {
  return db.prepare('SELECT * FROM orders WHERE id = ?').get(id);
}

export function addOrder(db, customer, item, cents) {
  return db.prepare('INSERT INTO orders (customer, item, cents) VALUES (?, ?, ?)')
    .run(customer, item, cents).lastInsertRowid;
}

export function deleteOrder(db, id) {
  db.prepare('DELETE FROM orders WHERE id = ?').run(id);
}
