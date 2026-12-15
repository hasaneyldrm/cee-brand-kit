import { CHARACTERS } from './characters.js';
import { isSoundOn, play, setSound } from './sound.js';

// Frame order in assets/heads/*.webp, written by blender/pack.py
const ANGLES = 7;
const CENTER = 3;
const BLINK_OFFSET = ANGLES;
const REACTION = ANGLES * 2;

const PIXELS_PER_ANGLE = 110;
const TURN_SPEED = 0.2;
const BLINK_MS = 130;
const TALK_MS = 900;

const heads = [];
let turning = false;

class Head {
  angle = CENTER;
  targetAngle = CENTER;
  blinking = false;
  reacting = false;
  hovered = false;

  constructor(button) {
    this.button = button;
    this.id = button.dataset.head;
    button.setAttribute('aria-label', `${CHARACTERS[this.id].name} ce-e desin`);
    button.innerHTML = '<span class="head-frame"></span><span class="head-bubble" aria-hidden="true">ce-e!</span>';
    this.picture = button.querySelector('.head-frame');
    this.picture.style.backgroundImage = `url(assets/heads/${this.id}.webp)`;
    this.draw();

    button.addEventListener('pointerenter', (event) => {
      if (event.pointerType === 'touch') return;
      this.hovered = true;
      this.talk();
    });
    button.addEventListener('pointerleave', () => {
      this.hovered = false;
      this.settle();
    });
    button.addEventListener('click', () => {
      if (!isSoundOn()) setSound(true);
      this.talk();
    });
  }

  draw() {
    const frame = this.reacting ? REACTION : Math.round(this.angle) + (this.blinking ? BLINK_OFFSET : 0);
    this.picture.style.backgroundPositionX = `${(frame / REACTION) * 100}%`;
  }

  lookAt(x) {
    const box = this.button.getBoundingClientRect();
    const offset = (x - box.left - box.width / 2) / PIXELS_PER_ANGLE;
    this.targetAngle = Math.min(ANGLES - 1, Math.max(0, CENTER + offset));
  }

  /** Move one step towards the target. Returns false once it is there. */
  turn() {
    const distance = this.targetAngle - this.angle;
    const moving = Math.abs(distance) > 0.04;
    this.angle = moving ? this.angle + distance * TURN_SPEED : this.targetAngle;
    this.draw();
    return moving;
  }

  blink() {
    this.blinking = true;
    this.draw();
    setTimeout(() => {
      this.blinking = false;
      this.draw();
    }, BLINK_MS);
  }

  talk() {
    this.reacting = true;
    this.draw();
    this.button.style.setProperty('--tilt', `${Math.random() * 10 - 5}deg`);
    this.button.classList.remove('is-talking');
    void this.button.offsetWidth; // restart the animation
    this.button.classList.add('is-up', 'is-talking');
    play('peekaboo', this.id);

    clearTimeout(this.talkTimer);
    this.talkTimer = setTimeout(() => {
      this.button.classList.remove('is-talking');
      if (!this.hovered) this.settle();
    }, TALK_MS);
  }

  settle() {
    this.reacting = false;
    this.button.classList.remove('is-up', 'is-talking');
    this.draw();
  }
}

export function setUpHeads() {
  for (const button of document.querySelectorAll('[data-head]')) heads.push(new Head(button));

  document.querySelector('#start-day').addEventListener('click', () => {
    heads.find((head) => head.button.closest('.greeting')).talk();
  });

  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  addEventListener('pointermove', (event) => {
    if (event.pointerType === 'touch') return;
    heads.forEach((head) => head.lookAt(event.clientX));
    startTurning();
  });
  document.documentElement.addEventListener('pointerleave', () => {
    heads.forEach((head) => (head.targetAngle = CENTER));
    startTurning();
  });
  heads.forEach(scheduleBlink);
}

function startTurning() {
  if (turning) return;
  turning = true;
  requestAnimationFrame(function step() {
    turning = heads.map((head) => head.turn()).includes(true);
    if (turning) requestAnimationFrame(step);
  });
}

function scheduleBlink(head) {
  setTimeout(
    () => {
      head.blink();
      scheduleBlink(head);
    },
    1800 + Math.random() * 4200,
  );
}
