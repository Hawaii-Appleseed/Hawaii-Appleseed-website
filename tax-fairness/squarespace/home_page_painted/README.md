# The painted front page of hitaxfairness.org

Live on [hitaxfairness.org](https://www.hitaxfairness.org/) since December 25, 2026. **This folder is the source of truth for it.**

The page's words, buttons, chart and cards are ordinary Squarespace blocks, edited in Squarespace. The paintings, the priority signs and the slight movement come from one piece of code, `front-page-code.html`, in the page's header code injection. Empty that field and the plain page is left.

## Where things are in Squarespace

| What | Where |
|---|---|
| The page | Pages > **Home** (`/home-page`, set as the homepage) |
| The code | Home > Page Settings > Advanced > Page Header Code Injection |
| The pictures | Assets > "Front page paintings" |
| The page before this one | Pages > **Home (old, Dec 2026)**, disabled |
| The chart and the cards | two code blocks on the page: `../../home_page_sections/treemap_section.html` and `taxes_pay_for_section.html` |

## Change something

**Words:** edit them on the page in Squarespace. The one exception is the three priority signs: their words are `PRIORITIES` in `build.mjs` and should say what [/2027-priorities](https://www.hitaxfairness.org/2027-priorities) says (`suite.mjs same` compares them).

**Layout, colors, signs, movement:** edit here, then try it over the live page before publishing.

```sh
npm install                                             # once; the checks need it, build.mjs does not
node build.mjs                                          # writes front-page-code.html
cd checks
NEW=../front-page-code.html node pictures.mjs try 390,844,2 1440,900,1    # look at it, phone and laptop
NEW=../front-page-code.html node suite.mjs same         # then move, load, phones, wide
```

`NEW=` swaps the new code into the live page inside a private test browser. Nothing is published, and visitor counters are blocked. Without `NEW=` the same commands check the live page as it is. Pictures land in `/tmp/tfc-front-page-checks`, or in `OUT=`.

**Publish:** paste the whole of `front-page-code.html` over the old code in Page Header Code Injection, save, reload the public page, and run the checks again without `NEW=`. Commit the same file, so this folder and the live page stay equal. Squarespace drops the last line break, nothing else.

**A new or repainted picture:** put it in `pictures/` as `front-NAME.webp`, upload it to the assets folder, put its address in `urls.json`, and build. `build.mjs` lists any picture that has no address yet. Give a changed picture a new name: the old address stays cached.

**Undo:** paste the previous `front-page-code.html` from git history. To drop the paintings altogether, empty the field. To go back to the old page, enable "Home (old, Dec 2026)" and set it as the homepage.

## Files

| File | Holds |
|---|---|
| `build.mjs` | puts it all together; the page's section ids and the signs' words |
| `page.css`, `scenes.js` | layout of the painted sections; the scenes and receipts |
| `hero.css`, `drift.js` | the opening view and its movement |
| `edges.json`, `coast-sizes.json` | brushed edges as inline pictures; sizes of the opening view's planes |
| `urls.json`, `pictures/` | each picture's Squarespace address; the pictures themselves |
| `checks/` | see below |
| `painting/` | how the pictures were made |

Section and block ids are Squarespace's own. If the page or a block is ever duplicated or recreated it gets new ones; update them in `build.mjs`, `page.css`, `scenes.js`, `checks/suite.mjs` and the two files in `../../home_page_sections/`. The phone rules in `../custom.css` that name the old home page's blocks do nothing here; `build.mjs` carries its own copies.

## Checks

| Command | Checks |
|---|---|
| `suite.mjs same` | words, links and headings are the page's own; signs match the priorities page |
| `suite.mjs move`, `load` | movement, reduced motion; how pictures load |
| `suite.mjs phones`, `wide` | text over paint, overlaps and cut-offs at many sizes; run each by itself, they are heavy. Sizes can be named: `phones 375x812` |
| `turn.mjs`, `back-to-top.mjs`, `bar.mjs` | turning a phone; the menu bar shrinking and growing; the announcement bar switched on |
| `links.mjs`, `menu.mjs`, `pace.mjs` | every link answers; menus over the painting; one phone on a slow connection |
| `safari.swift` | the page in Safari's engine (Mac only) |

## Style, as agreed

- Quiet oil painting: soft, lifted colors, navy text. 3D only as a slight drift between layers.
- No palms, no distinct mountains, few and small trees. Buildings are real local types and current, not dated.
- The page keeps its own headings, sentences and numbers. No invented headlines or slogans.
- Names, totals and opening lines need size, weight or color; small even text looks plain.
- Look at phone and laptop together.

## Painting

Only needed to make or change a picture. The large and private inputs are **not in this public repository**: the original coast photo and its layers, the sunset photo, the tree shapes, the 3D references and the full-size paintings. They are kept in a private working folder (ask whoever maintains the site), and `TFC_WORK` points to it:

```
$TFC_WORK/coast/   photo.jpg  layers.npz  sunset.webp
$TFC_WORK/trees/   three .npz tree shapes (painting/trees/README.md)
$TFC_WORK/ref/     3D reference pictures
$TFC_WORK/planes/  full-size paintings
```

```sh
export TFC_WORK=...   PY=python3                        # Python 3.12 with painting/requirements.txt
cd painting
./paint-all.sh grocery                                  # 3D reference, then the painting (-n: painting only)
$PY -I spots.py grocery                                 # its phone picture
$PY -I export.py homes street                           # laptop pictures
./coast/run.sh 2880 DIR && $PY -I coast/planes.py 2880 DIR ../pictures    # the opening view; again at 1440
$PY -I coast/evening.py                                 # the last section
(cd chart && node render.mjs jobs.json bill && $PY -I receipts.py bill) && $PY -I export.py receipts
(cd priorities && node land.mjs land.json post && $PY -I paintland.py post) && $PY -I export.py signs
```

The phone's receipts are drawn 0.9 as long as `pct` would make them, so in `chart/jobs.json` their `pct` is 14.1 and 10.1 times 0.9. Keep both on one factor: their lengths are the chart. `obj` is what lies on a receipt, `at` how far down. The papers lie `flat` and cast no shadow.

The street (`street` in `jobs.json`) is laid out so each building starts under its own amount on the page: `cx`, `wx`, `sx`, `gx` place the health center, apartments, school and store. It is painted wide; laptops show the middle, screens over 1,458 px all of it, scaled with the words. `checks/suite.mjs` does not check this line-up, so look at 1440 and 1920 after moving anything.

To look at the street from any side, set `TFC_TURN` to a file name ending in `.html`: `paint-all.sh` then writes the model there as one page at every redraw (`turn.mjs`, `scene/turn.js`). Served from a web server, an open tab picks up the newer model by itself and keeps its view.

Picket fences, and the grass at the foot of a tree, are painted by `yard.py` over the finished scene: `fence` and a tree's `seat` in `jobs.json`. The general brushes are wider than a picket and smear them.

Set `OUT=DIR/` on `export.py`, `spots.py` or `evening.py` to try a picture without replacing the published one. Each script's first lines list its names. Repainting gives the published pictures back exactly, except `front-evening-sky.webp`, which comes out a touch darker than the one in use (it was painted with an earlier version of the script).
