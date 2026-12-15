import { CHARACTERS } from './characters.js';
import { isSoundOn, play, renderSamples, setSound } from './sound.js';

const BAR_WIDTH = 6;
const BAR_STEP = 12;

export function setUpSoundButtons() {
  const toggle = document.querySelector('#sound-toggle');
  document.addEventListener('soundchange', () => {
    toggle.textContent = isSoundOn() ? 'Sesi kapat' : 'Sesi aç';
    toggle.setAttribute('aria-pressed', isSoundOn());
  });
  toggle.addEventListener('click', () => {
    setSound(!isSoundOn());
    play('peekaboo');
  });

  const voices = Object.keys(CHARACTERS);
  let turn = 0;
  for (const button of document.querySelectorAll('[data-sound]')) {
    button.addEventListener('click', () => {
      if (!isSoundOn()) setSound(true);
      play(button.dataset.sound, voices[turn++ % voices.length]);
    });
    const canvas = button.querySelector('canvas');
    renderSamples(button.dataset.sound).then((samples) => {
      new ResizeObserver(() => drawWaveform(canvas, samples)).observe(canvas);
    });
  }
}

function drawWaveform(canvas, samples) {
  const width = (canvas.width = canvas.clientWidth * 2);
  const height = (canvas.height = canvas.clientHeight * 2);
  const count = Math.floor(width / BAR_STEP);
  const chunk = samples.length / count;
  const peaks = Array.from({ length: count }, (_, i) =>
    samples.slice(i * chunk, (i + 1) * chunk).reduce((peak, sample) => Math.max(peak, Math.abs(sample)), 0),
  );
  const loudest = Math.max(...peaks);

  const pen = canvas.getContext('2d');
  pen.fillStyle = getComputedStyle(canvas).color;
  peaks.forEach((peak, i) => {
    const bar = Math.max(BAR_WIDTH, (peak / loudest) * height);
    pen.beginPath();
    pen.roundRect(i * BAR_STEP, (height - bar) / 2, BAR_WIDTH, bar, BAR_WIDTH / 2);
    pen.fill();
  });
}
