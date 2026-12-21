'use strict';

const byId = id => document.getElementById(id);
const editor = byId('editor');
const title = byId('title');
const owner = byId('owner');
const labels = { pending: '待复核', confirmed: '已确认', dismissed: '已忽略' };

let items = startReview();

function renderSources(current) {
  const rows = items.map(item => {
    const row = document.createElement('li');
    const label = document.createElement('span');
    const quote = document.createElement('p');
    label.className = item.status;
    label.textContent = item === current ? '复核中' : labels[item.status];
    quote.textContent = item.source;
    if (item === current) row.setAttribute('aria-current', 'step');
    row.append(label, quote);
    return row;
  });
  byId('sources').replaceChildren(...rows);
}

function renderTasks(tasks) {
  byId('count').textContent = tasks.length;
  byId('empty').hidden = tasks.length > 0;
  const rows = tasks.map(task => {
    const row = document.createElement('li');
    const name = document.createElement('strong');
    const person = document.createElement('span');
    name.textContent = task.title;
    person.textContent = task.owner;
    row.append(name, person);
    return row;
  });
  byId('tasks').replaceChildren(...rows);
}

function render() {
  const current = items.find(item => item.status === 'pending');
  const tasks = listTasks(items);
  const reviewed = items.filter(item => item.status !== 'pending').length;
  renderSources(current);
  renderTasks(tasks);

  byId('error').textContent = '';
  byId('progress').textContent = '已处理 ' + reviewed + ' / ' + items.length;
  editor.hidden = !current;
  byId('complete').hidden = Boolean(current);
  if (current) {
    byId('step').textContent = '复核建议 ' + (reviewed + 1);
    editor.dataset.id = current.id;
    title.value = current.title;
    owner.value = current.owner;
  } else {
    byId('step').textContent = '复核完成';
    byId('summary').textContent =
      '已加入 ' + tasks.length + ' 条待办，已忽略 ' + (items.length - tasks.length) + ' 条建议。';
  }
}

function applyDecision(action) {
  try {
    items = decide(items, editor.dataset.id, action, { title: title.value, owner: owner.value });
  } catch (error) {
    // 校验失败时不重绘表单，保留记录人已输入的内容。
    byId('error').textContent = error.message;
    (!title.value.trim() ? title : owner).focus();
    return;
  }
  render();
  byId('step').focus({ preventScroll: true });
}

editor.addEventListener('submit', event => {
  event.preventDefault();
  applyDecision('confirm');
});
byId('dismiss').addEventListener('click', () => applyDecision('dismiss'));
byId('restart').addEventListener('click', () => {
  items = startReview();
  render();
  byId('step').focus({ preventScroll: true });
});
render();
