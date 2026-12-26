import test from 'node:test';
import assert from 'node:assert/strict';
import { openDb, addOrder, listOrders } from '../src/db.js';
import { applyDiscount } from '../src/discount.js';

test('customers see their own orders', () => {
  const db = openDb();
  addOrder(db, 'ada', 'lamp', 2500);
  addOrder(db, 'bob', 'chair', 4000);
  assert.deepEqual(listOrders(db, 'ada').map(o => o.item), ['lamp']);
});

test('discount', () => assert.equal(applyDiscount(2000, 10), 1800));
