import { play } from './sound.js';

const COPIED_MS = 1200;

export function setUpKit() {
  for (const swatch of document.querySelectorAll('.palette button')) {
    const label = swatch.querySelector('span');
    const hex = label.textContent;
    swatch.addEventListener('click', () => copy(hex, label));
  }

  for (const input of document.querySelectorAll('.switch')) {
    input.addEventListener('change', () => play(input.checked ? 'add' : 'undo'));
  }

  showTokens();
}

async function showTokens() {
  const code = document.querySelector('#tokens');
  const response = await fetch('css/tokens.css');
  code.textContent = await response.text();
  const button = document.querySelector('#copy-tokens');
  button.addEventListener('click', () => copy(code.textContent, button));
}

async function copy(text, label) {
  label.dataset.label ??= label.textContent;
  await navigator.clipboard.writeText(text);
  label.textContent = 'Kopyalandı';
  setTimeout(() => (label.textContent = label.dataset.label), COPIED_MS);
}
