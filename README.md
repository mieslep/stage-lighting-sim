# Stage lighting simulator

A practice light board for students. Type commands or use the on-screen controls, and a photo-based view of the stage lights up to match. Record cues with fade times, run them with Go, and see where each light lands on the stage plan.

**Open it:** https://mieslep.github.io/stage-lighting-sim/

## Privacy

There are no accounts, cookies, analytics or requests to other sites. Shows are saved in the browser's local storage on the student's own device. To move a show to another device, use "Save or load show" and copy the text.

## How it works

The site is plain HTML and JavaScript in `docs/`, with no build step.

- `index.html`: the board, the stage view and the stage plan
- `maps.js`: one brightness map per light, made from photos of each light on its own
- `plan.js`: where each light lands, in feet

To run it on your computer:

    python -m http.server 8765 --directory docs

then open http://localhost:8765.

## Scripts

`tools/` holds the Python scripts that make the light data and the printed light map. They need the original stage photos, which are not in this repository. `python tools/onefile.py simulator.html` packs the site into one file that opens without a server, and does not need the photos.

## Limits

Colors and brightness are close, not exact. Lights 2, 5, 13, 20, 21, 22 and 32 are adjusted estimates, not straight photos. Check the final look on the real stage.

## License

MIT
