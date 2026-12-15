# Cee

A free brand kit built around six 3D heads that peek over an app window. They follow your cursor, blink, and say "ce-e!" (Turkish for peekaboo) when you hover over them.

[Live demo](https://hasaneyldrm.github.io/cee-brand-kit/) · [Download the kit](https://github.com/hasaneyldrm/cee-brand-kit/releases/latest/download/cee-brand-kit.zip)

![Logo, typeface, characters, colours and components of the Cee brand kit](docs/overview.webp)

Use it in your own project, commercial or not. Change the name and the colours and make it yours. The text in the demo is in Turkish.

## What's in the download

- `logo/`: the logo for light and dark backgrounds
- `png/`: characters, moods and app icon with transparent backgrounds
- `icons/`: line icons as separate SVG files
- `boards/`: typography, colour and interface rules as images, in Turkish
- `web/`: the demo page and the Blender scripts, same as this repository

## Run the demo

There is no build step and nothing to install. The page uses JS modules, which browsers won't load from `file://`, so start a local server in the folder that contains `index.html`:

```sh
python3 -m http.server
```

Then open http://localhost:8000.

## Use it in your project

**Colours, corners, shadows and motion** are CSS variables in `css/tokens.css`. Copy that file to get the look without the rest.

**The heads** don't need a 3D engine. Each character is one image with 15 frames: seven angles, the same seven with eyes closed, and one reaction. `js/heads.js` picks the frame from the cursor position.

**The voices** aren't audio files. `js/sound.js` synthesises them with Web Audio, and each character has its own pitch and mouth size. Browsers block sound until the first click, so it starts muted.

## Change the characters

Hair, skin, glasses and expressions are set in `blender/characters.py`. Tested with Blender 5.2. `pack.py` needs Pillow.

```sh
blender -b --factory-startup --python blender/render.py -- renders
python3 blender/pack.py renders assets
```

To render only one part, add `icon`, `moods`, `heads` or `portraits` to the end of the first command.

## License

[MIT](LICENSE). Keep the license notice when you redistribute the files. The typeface is [Onest](https://fonts.google.com/specimen/Onest), loaded from Google Fonts under its own open license.

Cee is a concept brand. The people, tasks and numbers on the screens are made up.
