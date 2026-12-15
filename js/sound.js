// Every sound is synthesised, so there are no audio files to load.
// Browsers only allow audio after a click, which is why it starts off.

const VOICES = {
  defne: { pitch: 330, mouth: 1.08 },
  mert: { pitch: 150, mouth: 0.9 },
  zeynep: { pitch: 290, mouth: 1.04 },
  deniz: { pitch: 112, mouth: 0.84 },
  ece: { pitch: 370, mouth: 1.12 },
  kaan: { pitch: 190, mouth: 0.95 },
};

// Resonances of an open "e". A bigger mouth factor sounds like a smaller person.
const FORMANTS = [
  { frequency: 480, q: 5, gain: 1 },
  { frequency: 1850, q: 9, gain: 0.5 },
  { frequency: 2600, q: 10, gain: 0.22 },
];

const SILENCE = 0.0001; // exponential ramps can't reach zero

const SOUNDS = {
  peekaboo(output, start, voice = 'ece') {
    const { pitch, mouth } = VOICES[voice];
    consonant(output, start);
    vowel(output, start + 0.03, { from: pitch, to: pitch * 0.97, duration: 0.13, mouth, volume: 0.5 });
    vowel(output, start + 0.19, { from: pitch * 1.26, to: pitch * 1.5, duration: 0.27, mouth, volume: 0.55 });
  },
  done(output, start) {
    tone(output, start, { from: 660, duration: 0.12, volume: 0.16 });
    tone(output, start + 0.08, { from: 990, duration: 0.24, volume: 0.16 });
  },
  undo(output, start) {
    tone(output, start, { from: 520, to: 330, duration: 0.14, volume: 0.14 });
  },
  add(output, start) {
    tone(output, start, { from: 300, to: 760, duration: 0.12, volume: 0.2 });
  },
  tap(output, start) {
    tone(output, start, { from: 1100, to: 700, duration: 0.045, volume: 0.09, type: 'triangle' });
  },
};

let context = null;
let enabled = false;

export const isSoundOn = () => enabled;

/** Call from a click handler. */
export function setSound(on) {
  enabled = on;
  if (on) {
    context ??= new AudioContext();
    context.resume();
  }
  document.dispatchEvent(new CustomEvent('soundchange'));
}

export function play(name, voice) {
  if (enabled) SOUNDS[name](context.destination, context.currentTime + 0.01, voice);
}

/** Render a sound to samples, to draw its waveform. */
export async function renderSamples(name, seconds = 0.52, sampleRate = 22050) {
  const offline = new OfflineAudioContext(1, seconds * sampleRate, sampleRate);
  SOUNDS[name](offline.destination, 0.01);
  const buffer = await offline.startRendering();
  return buffer.getChannelData(0);
}

function envelope({ context }, start, { attack, duration, volume }) {
  const gain = context.createGain();
  gain.gain.setValueAtTime(SILENCE, start);
  gain.gain.exponentialRampToValueAtTime(volume, start + attack);
  gain.gain.exponentialRampToValueAtTime(SILENCE, start + duration);
  return gain;
}

function oscillator({ context }, start, { type, from, to, glide, duration }) {
  const source = context.createOscillator();
  source.type = type;
  source.frequency.setValueAtTime(from, start);
  source.frequency.exponentialRampToValueAtTime(to, start + glide);
  source.start(start);
  source.stop(start + duration + 0.03);
  return source;
}

function tone(output, start, { from, to = from, duration, volume, type = 'sine' }) {
  oscillator(output, start, { type, from, to, glide: duration * 0.6, duration })
    .connect(envelope(output, start, { attack: 0.006, duration, volume }))
    .connect(output);
}

function vowel(output, start, { from, to, duration, mouth, volume }) {
  const source = oscillator(output, start, { type: 'sawtooth', from, to, glide: duration * 0.7, duration });
  const loudness = envelope(output, start, { attack: 0.025, duration, volume });
  for (const { frequency, q, gain } of FORMANTS) {
    const filter = new BiquadFilterNode(output.context, { type: 'bandpass', frequency: frequency * mouth, Q: q });
    source.connect(filter).connect(new GainNode(output.context, { gain })).connect(loudness);
  }
  loudness.connect(output);
}

function consonant(output, start) {
  const { context } = output;
  const noise = context.createBuffer(1, context.sampleRate * 0.05, context.sampleRate);
  const samples = noise.getChannelData(0);
  for (let i = 0; i < samples.length; i++) {
    samples[i] = (Math.random() * 2 - 1) * (1 - i / samples.length);
  }
  const source = new AudioBufferSourceNode(context, { buffer: noise });
  source
    .connect(new BiquadFilterNode(context, { type: 'bandpass', frequency: 3600, Q: 1.2 }))
    .connect(new GainNode(context, { gain: 0.12 }))
    .connect(output);
  source.start(start);
}
