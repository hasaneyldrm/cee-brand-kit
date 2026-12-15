import { avatar } from './characters.js';
import { play } from './sound.js';

const BUG = 'Hata';
const MAX_VISIBLE = 4;

const counts = { todo: 12, doing: 8, testing: 5, done: 14 };

const tasks = {
  todo: [
    { title: 'Takvim bağlantısını ekle', tag: 'İstek', owner: 'defne' },
    { title: 'Paylaş butonu çalışmıyor', tag: BUG, owner: 'mert' },
  ],
  doing: [
    { title: 'Seçili işleri toplu düzenle', tag: 'Fikir', owner: 'ece' },
    { title: 'Ödeme ekranını test et', tag: BUG, owner: 'kaan' },
  ],
  done: [{ title: 'Geri bildirimi tarihe göre sırala', tag: 'İstek', owner: 'zeynep' }],
};

// "Yeni görev" adds these in turn.
const ideas = [
  { title: 'Boş liste ekranını çiz', tag: 'Fikir', owner: 'deniz' },
  { title: 'Giriş kodu geç geliyor', tag: BUG, owner: 'zeynep' },
  { title: 'Haftalık özet e-postası', tag: 'İstek', owner: 'ece' },
];

const board = document.querySelector('#board');
const listOf = (status) => board.querySelector(`[data-list="${status}"]`);
const statusIcon = (status) =>
  `<svg class="status" aria-hidden="true"><use href="assets/icons.svg#status-${status}"/></svg>`;

let onlyBugs = false;
let nextIdea = 0;

export function setUpBoard() {
  for (const [status, items] of Object.entries(tasks)) {
    listOf(status).append(...items.map((task) => createTask(task, status)));
  }
  showCounts();

  document.querySelector('#add-task').addEventListener('click', addTask);
  document.querySelector('#only-bugs').addEventListener('click', toggleBugs);
  setUpMenu();
}

function createTask({ title, tag, owner }, status) {
  const task = document.createElement('div');
  task.className = 'task';
  task.dataset.status = status;
  task.dataset.tag = tag;
  task.innerHTML = `
    <div class="task-row">
      <button class="task-check" type="button" aria-label="${title}: bitti" aria-pressed="${status === 'done'}">
        ${statusIcon(status)}
      </button>
      <p class="task-title"><span>${title}</span></p>
      <span class="tag">${tag}</span>
      ${avatar(owner)}
    </div>`;

  // Unchecking puts a task back where it was.
  const openStatus = status === 'done' ? 'doing' : status;
  task.querySelector('.task-check').addEventListener('click', () => {
    moveTask(task, task.dataset.status === 'done' ? openStatus : 'done');
  });
  return task;
}

function moveTask(task, status) {
  const isDone = status === 'done';
  counts[task.dataset.status]--;
  counts[status]++;
  task.dataset.status = status;
  task.classList.toggle('just-done', isDone);

  const check = task.querySelector('.task-check');
  check.innerHTML = statusIcon(status);
  check.setAttribute('aria-pressed', isDone);

  showCounts();
  play(isDone ? 'done' : 'undo');
}

function addTask() {
  const task = createTask(ideas[nextIdea++ % ideas.length], 'todo');
  task.classList.add('is-new');
  const list = listOf('todo');
  list.prepend(task);
  if (list.children.length > MAX_VISIBLE) list.lastElementChild.remove();

  counts.todo++;
  filterTasks();
  showCounts();
  play('add');
}

function toggleBugs({ currentTarget }) {
  onlyBugs = !onlyBugs;
  currentTarget.setAttribute('aria-pressed', onlyBugs);
  filterTasks();
  play('tap');
}

function filterTasks() {
  for (const task of board.querySelectorAll('.task')) {
    task.classList.toggle('is-hidden', onlyBugs && task.dataset.tag !== BUG);
  }
}

function showCounts() {
  for (const [status, count] of Object.entries(counts)) {
    document.querySelector(`[data-bar="${status}"]`).style.setProperty('--count', count);
    const label = document.querySelector(`[data-count="${status}"]`);
    if (label) label.textContent = count;
  }
}

function setUpMenu() {
  const menu = document.querySelector('.menu');
  const buttons = [...menu.querySelectorAll('button')];
  buttons.forEach((button, index) => {
    button.addEventListener('click', () => {
      buttons.forEach((other) => other.removeAttribute('aria-current'));
      button.setAttribute('aria-current', 'page');
      menu.style.setProperty('--selected', index);
      play('tap');
    });
  });
}
