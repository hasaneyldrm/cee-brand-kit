// ground: the pastel each character stands on
export const CHARACTERS = {
  defne: { name: 'Defne', ground: 'leaf' },
  mert: { name: 'Mert', ground: 'sky' },
  zeynep: { name: 'Zeynep', ground: 'lilac' },
  deniz: { name: 'Deniz', ground: 'sky' },
  ece: { name: 'Ece', ground: 'peach' },
  kaan: { name: 'Kaan', ground: 'butter' },
};

export const avatar = (id, size = '') => `
  <img class="avatar ${size}" style="--ground: var(--${CHARACTERS[id].ground})"
       src="assets/portraits/${id}.webp" alt="${CHARACTERS[id].name}">`;
