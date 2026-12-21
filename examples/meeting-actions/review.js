'use strict';

// 两条固定建议代替模型输出，便于反复检验同一条业务规则。
function startReview() {
  return [
    {
      id: 'list',
      source: '陈禾周四下班前把试用名单发给客服组。',
      title: '发送试用名单',
      owner: '陈禾',
      status: 'pending',
    },
    {
      id: 'region',
      source: '要不要开放华南区试用，下次会上再定。',
      title: '开放华南区试用',
      owner: '',
      status: 'pending',
    },
  ];
}

function decide(items, id, action, edits = {}) {
  const current = items.find(item => item.id === id);
  if (!current) throw new Error('找不到这条建议。');
  if (current.status !== 'pending') throw new Error('这条建议已经处理过了。');

  let next;
  if (action === 'dismiss') {
    next = { ...current, status: 'dismissed' };
  } else if (action === 'confirm') {
    const title = (edits.title ?? current.title).trim();
    const owner = (edits.owner ?? current.owner).trim();
    if (!title || !owner) throw new Error('请填写待办内容和负责人。');
    next = { ...current, title, owner, status: 'confirmed' };
  } else {
    throw new Error('未知的复核操作。');
  }

  return items.map(item => item.id === id ? next : item);
}

// 只有一份状态。每次从已确认的建议计算待办，避免维护两份清单。
function listTasks(items) {
  return items.filter(item => item.status === 'confirmed');
}

if (typeof module !== 'undefined') {
  module.exports = { startReview, decide, listTasks };
}
