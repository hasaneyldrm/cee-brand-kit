// The head sits behind the ledge. The clip hides it when it ducks.
const mark = (clipId) => `
  <svg viewBox="4 8 56 46" aria-hidden="true">
    <clipPath id="${clipId}"><path d="M0 0h64v40H0z"/></clipPath>
    <g clip-path="url(#${clipId})">
      <g class="peeker">
        <path class="face" d="M15 46V29a17 17 0 0 1 34 0v17z"/>
        <g class="eyes">
          <ellipse cx="26" cy="29" rx="2.8" ry="4"/>
          <ellipse cx="38" cy="29" rx="2.8" ry="4"/>
        </g>
      </g>
    </g>
    <rect class="ledge" x="5" y="39" width="54" height="12" rx="6"/>
  </svg>`;

export function setUpLogos() {
  document.querySelectorAll('.wordmark').forEach((wordmark, index) => {
    wordmark.insertAdjacentHTML('afterbegin', mark(`ledge-${index}`));
  });
}
