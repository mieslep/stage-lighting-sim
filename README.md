# Stage lighting simulator

A practice light board for students. Eight short lessons teach the board one step at a time, from turning on a light to saving a show. Full simulator mode is the same board without the help. A floating stage window shows photos of the stage lit to match, or a plan of where each light lands.

**Open it:** https://stage-lighting-sim.sparkling-cake-a740.workers.dev/

## Privacy

There are no accounts, cookies or analytics, and the page loads nothing from other sites. Cloudflare hosts it and, like any web host, handles visitors' connections. Shows, their versions and lesson progress are saved in the browser's local storage on the student's own device. To move a show to another device, open the Browser tab and use Download, then "Open a downloaded show" on the other one.

## How it works

The site is plain HTML and JavaScript in `docs/`, with no build step.

- `index.html`: the board, the stage window and saved shows
- `lessons.js`: the guided lessons, written as plain steps
- `actor.js`: the stand-in actor, the looks you can mix and match, and how light falls on them, which is an estimate
- `maps.js`: one brightness map per light, made from photos of each light on its own
- `plan.js`: where each light lands, in feet

Cloudflare publishes `docs/` on every push to `main`, using `wrangler.jsonc`.

To run it on your computer:

    python -m http.server 8765 --directory docs

then open http://localhost:8765.

## Scripts

`tools/` holds the Python scripts that make the light data and the printed light map. They need the original stage photos, which are not in this repository. `python tools/onefile.py simulator.html` packs the site into one file that opens without a server, and does not need the photos.

## Limits

Colors and brightness are close, not exact. Lights 2, 5, 13, 20, 21, 22 and 32 are adjusted estimates, not straight photos. Check the final look on the real stage.

## License

MIT
