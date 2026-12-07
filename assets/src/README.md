# Image sources

The JPEGs in this folder are crops of photos that were already in this repository. `assets/build.py` embeds them into the SVGs.

| File | Source | Command |
|---|---|---|
| `figure-case-wide.jpg` | `assets/alex-hero-figure.png` | `ffmpeg -i assets/alex-hero-figure.png -vf "scale=-2:1080,crop=424:1080" -q:v 4 assets/src/figure-case-wide.jpg` |
| `figure-case-narrow.jpg` | `assets/alex-hero-figure.png` | `ffmpeg -i assets/alex-hero-figure.png -vf "crop=1086:1448*0.62:0:20,scale=-2:436,crop=288:436" -q:v 4 assets/src/figure-case-narrow.jpg` |
| `portrait.jpg` | `assets/alex-avatar.jpg` | `ffmpeg -i assets/alex-avatar.jpg -vf "scale=480:480" -q:v 4 assets/src/portrait.jpg` |
