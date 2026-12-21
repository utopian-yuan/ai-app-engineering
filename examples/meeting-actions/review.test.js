'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { startReview, decide, listTasks } = require('./review.js');

test('收到两条建议时，待办清单仍为空', () => {
  const items = startReview();
  assert.equal(items.length, 2);
  assert.deepEqual(listTasks(items), []);
});

test('记录人修正内容后再确认，保留原话与修改后的结果', () => {
  const original = startReview();
  const updated = decide(original, 'list', 'confirm', {
    title: ' 周四下班前将试用名单发给客服组 ',
    owner: ' 陈禾 ',
    source: '这段话不能覆盖原文',
  });
  assert.deepEqual(listTasks(updated), [{
    id: 'list',
    title: '周四下班前将试用名单发给客服组',
    owner: '陈禾',
    source: '陈禾周四下班前把试用名单发给客服组。',
    status: 'confirmed',
  }]);
  assert.deepEqual(listTasks(original), []);
  assert.equal(updated[1].status, 'pending');
});

test('空白标题或缺少负责人时保留待复核状态', () => {
  const items = startReview();
  assert.throws(() => decide(items, 'list', 'confirm', { title: '  ' }), /请填写/);
  assert.throws(() => decide(items, 'region', 'confirm'), /请填写/);
  assert.throws(() => decide(items, 'list', 'confirm', { owner: '  ' }), /请填写/);
  assert.deepEqual(items, startReview());
});

test('忽略未决提议后，清单中只有已确认的事项', () => {
  let items = decide(startReview(), 'region', 'dismiss');
  assert.equal(items[1].status, 'dismissed');
  assert.deepEqual(listTasks(items), []);
  items = decide(items, 'list', 'confirm');
  assert.deepEqual(listTasks(items).map(item => item.id), ['list']);
});

test('同一条建议不能重复确认或事后改判', () => {
  for (const action of ['confirm', 'dismiss']) {
    const items = decide(startReview(), 'list', action);
    for (const retry of ['confirm', 'dismiss']) {
      assert.throws(() => decide(items, 'list', retry), /处理过/);
    }
    assert.equal(listTasks(items).length, action === 'confirm' ? 1 : 0);
  }
});

test('未知编号和未定义的操作都不能生成待办', () => {
  const items = startReview();
  assert.throws(() => decide(items, 'missing', 'confirm'), /找不到/);
  assert.throws(() => decide(items, 'list', 'publish'), /未知/);
  assert.deepEqual(listTasks(items), []);
});
