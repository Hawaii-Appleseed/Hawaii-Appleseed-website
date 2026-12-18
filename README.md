# Hawaiʻi Appleseed — website & tools

Source for the Hawaiʻi Appleseed Center for Law & Economic Justice web presence,
plus the data tools that feed it.

**Start here if you're new (human or AI):** read this file, then
[`CLAUDE.md`](CLAUDE.md) for the non-negotiable brand/engineering rules.

---

## The two deploy models (read this first — it explains most of the layout)

This repo publishes in **two different ways**, and confusing them is the
single most common mistake.

### 1. Squarespace paste-in pages

`hiappleseed.org` runs on **Squarespace**. The main marketing pages here are
*not* served from this repo — they're built into paste-ready blobs and manually
injected into Squarespace Code Blocks.

```
<page>.html  ──(scripts/build_squarespace.py)──►  squarespace-ready/<page>.html  ──(paste by hand)──►  hiappleseed.org/<slug>
```

**Always paste from `squarespace-ready/`, never the raw root file** — the raw
file has un-rewritten asset paths and internal links, and pasting it produces
missing images plus a duplicated footer.

Regenerate + copy to the clipboard in one step with the pipeline CLI
([`scripts/squarespace.py`](scripts/squarespace.py)):

```bash
python3 scripts/squarespace.py our-team        # rebuild, payload on clipboard
python3 scripts/squarespace.py our-team --go   # rebuild + push + open the editor
python3 scripts/squarespace.py                 # list every target
python3 scripts/squarespace.py --all           # rebuild everything, no copy
```

It resolves any target in the repo: pages built by `build_squarespace.py`
(copied from `squarespace-ready/`), hand-authored snippets like
`header-search` / `footer` / `video-hero` (copied as-is), and **any other
page or sub-site directory** via a generic embed builder — e.g.
`python3 scripts/squarespace.py snap-medicaid-timeline` regenerates
`snap-medicaid-timeline/squarespace-inject.html`. The generic builder
auto-scopes CSS under a wrapper id for standalone pages, rewrites
`window.onload`/`DOMContentLoaded` init to survive post-load injection,
absolutizes assets, remaps internal links, attaches the ʻokina fonts, and
entity-encodes non-ASCII. To make a brand-new page embeddable, just run it
through the CLI — no per-page code needed.

(`python3 scripts/build_squarespace.py` alone still works and only rebuilds
`squarespace-ready/`.)

### One command: `--go`

```bash
python3 scripts/squarespace.py our-team --go
```

Rebuilds, checks the live page and stops if it's already current, commits and
pushes the payload, puts it on the clipboard, focuses the Squarespace admin tab,
opens the right page and Code Block, pastes, saves, and then **verifies against
the live page** (fetched fresh, retried for up to a minute) before claiming
success. `--force` publishes anyway; `--no-push` skips the git half.
`--chrome-profile DIR` does the browser half in a Chrome of its own instead of
your everyday one, for a Mac nobody is sitting at (below).

Nothing waits on the GitHub Pages deploy any more — the payload travels on the
clipboard, so there's no ~90s round trip.

#### The one thing you must not get wrong

**A synthetic paste does not survive the save.** Dispatching a `ClipboardEvent`
with a `DataTransfer` updates CodeMirror's view *and* enables SAVE — Squarespace's
change tracking fires — but Squarespace serialises the block from a model the
synthetic event never reaches, so the save writes back the **old** content.

This cost a live page and a lot of confusion on 2026-08-31: `taxes-budget` staged
all 2,686 correct lines, SAVE lit up, it saved, and the live page was byte-identical
to before. **Never treat "SAVE lit up" as evidence. Only the live page is evidence** —
which is why `--go` re-checks it at the end.

What persists is a **real `Cmd+V`**, driven through System Events. `--go` does that
for you, with three traps already handled:

* **Window focus.** Find-tab, focus-window, verify and keystroke must be a *single*
  `osascript`; any process boundary in between hands focus back. It guards on the
  front tab's URL first — an early version pasted 100KB into a Google Form because
  Chrome's front window held a different tab.
* **Editor focus.** `cm.focus()` must be the last thing before the paste. If focus
  is on `#sqs-site-frame`, the keystrokes go into the preview and the editor panel
  silently closes with SAVE still disabled.
* **Opening the block.** Scroll the block's *top edge* into view
  (`scrollTo(scrollY + rect.top - 120)`). `scrollIntoView({block:'center'})` is wrong
  for tall blocks — a 4,400px block puts its top ~1,900px above the viewport and the
  click lands off-screen.

Pages are chosen by the path they **preview**, never by sidebar title: several pages
share a title, and the live issue pages sit in the lower sidebar cluster near
*Deleted Pages*.

#### Requirement

Opening the block needs Chrome's **View > Developer > Allow JavaScript from Apple
Events** (one-time). Without it `--go` still rebuilds, checks, pushes, copies the
payload and focuses the tab, then prints the four manual steps and exits non-zero.
With `--chrome-profile` none of this applies.

#### Two Chrome-scripting gotchas, already handled

`execute javascript` is **synchronous**: hand it an `async` IIFE and you get back
the *Promise*, which serialises to an empty string. `chrome_js()` therefore kicks
async work into a global and polls for the result. If you write new page-driving
JS, keep that shape.

It also addresses the admin tab **by URL**, never "active tab of front window" —
the front tab can be anything, and running the verify step (which clicks SAVE)
against the wrong page is not worth risking.

#### If a block looks empty

`--go` refuses when a page's Code Block renders as a bare `"Code"` placeholder,
rather than paste into a block it can't read. That state can be transient — a
stray paste into the preview iframe leaves a page looking like this until it's
reloaded. Re-run before concluding the page is broken; a healthy block reports
tens of thousands of characters and an "Embedded Scripts" placeholder.

#### On a Mac nobody is sitting at: `--chrome-profile`

```bash
python3 scripts/squarespace.py --login --chrome-profile ~/squarespace-chrome   # once, by a person
python3 scripts/squarespace.py --check --chrome-profile ~/squarespace-chrome   # still logged in?
python3 scripts/squarespace.py housing --check --chrome-profile ~/squarespace-chrome
python3 scripts/squarespace.py housing --go --chrome-profile ~/squarespace-chrome
```

With `--chrome-profile`, `--go` starts a Chrome of its own on that profile and
drives it over Chrome's DevTools pipe (`--remote-debugging-pipe`) rather than the
admin tab in your everyday Chrome. Nothing goes through System Events, so it needs
no Apple Events setting, no Accessibility permission and no window in front, and
it never touches the windows you have open. It is meant for a Mac nobody is
sitting at: while its Chrome runs it holds the display awake (`caffeinate`),
because a sleeping display can stop the frames the admin's panels wait on.

The paste is still a real one. The payload is put on the clipboard from inside
the admin page (clipboard access is granted to that page only), and Chrome then
receives `Cmd+A` and `Cmd+V` as trusted key events, so CodeMirror gets the
trusted paste event that survives the save. The same page-driving JS opens the
block and clicks SAVE, and the live page is still the only evidence.

* **Log in once.** `--login` opens an ordinary Chrome window on the profile at the
  Squarespace admin. A person logs in there (on that Mac or over Screen Sharing)
  and quits that window. Keep the profile outside the repo: it holds a logged-in
  Squarespace session.
* **`--check`** says whether the profile is still logged in. Given a page, it also
  opens that page's Code Block and stops: nothing is pasted or saved.
* **When the log-in expires**, `--go` stops before pasting, exits non-zero and
  prints the `--login` command to run.
* `--go` quits any window still open on that profile first, because a second
  Chrome on the same profile would only hand over to it, and closes its own
  Chrome when it is done.

### `--status`: which live pages have drifted

```bash
python3 scripts/squarespace.py --status            # every target
python3 scripts/squarespace.py our-team --status   # just one
```

Squarespace serves a Code Block verbatim, so a page's whole payload appears
character-for-character in the live HTML. That makes drift directly checkable:

| | |
|---|---|
| `current` | the live page contains this exact payload |
| `STALE` | it has an older paste of this payload — republish |
| `alternate` | another variant is the one live at that URL (`our-mission` vs `our-mission-light`) |
| `absent` | none of the payload is there; that page isn't driven by this Code Block |
| `n/a` | built but deliberately never pasted — see `NOT_PASTE_TARGETS` |

Two things this got wrong before they were fixed, worth not re-introducing:
sweeping every page as fast as possible earns a **429** from Squarespace (the
sweep is paced and retries once), and "is some version of this payload live?"
must NOT be keyed on the generated `PASTE-READY` header — pastes predating that
header are still real pastes, and the SNAP/Medicaid timeline is one. It samples
verbatim chunks from the payload's interior instead.

Four payloads are marked `n/a` in `NOT_PASTE_TARGETS`, so they stop reading as a
drift backlog. `blog`, `publications` and `in-the-news` are Squarespace **blog
collections** (verified via `?format=json`: type 1, 20 items each) — a collection
index has no block to paste into, and converting one to a regular page would break
every `/blog/<post>` URL and the way staff publish. Their repo versions render
`publications.json` / `news.json` for the GitHub Pages mirror, which is why they're
still maintained. `ufsm` is different: `/universal-free-school-meals` *is* an
ordinary page, and `build_ufsm()` produces a working embed — it was simply never
pasted, and the live page has no Code Block to paste into (publishing it would need
an add-a-Code-Block step, and it's a content decision: the repo version is much
richer than what's live). `--go` refuses all four unless `--force`.

Pages missing from `INTERNAL_LINK_MAP` (it only lists link targets) need an
entry in `LIVE_PATH_EXTRA`; generic injects are assumed to live at `/<dir>`.

There is no per-page URL to open instead, which is why the snippet does the
navigating: Squarespace 7.1 keeps the URL at `/config/pages` no matter which
page is selected, and `/config/<slug>` redirects to Home — both verified live.
The snippet finds the page by its **sidebar title**, which comes from
`PAGE_TITLES` in `squarespace.py` (filename ≠ live slug ≠ sidebar
title), falling back to the live site's own title for the slug. A target with no
known title still works — open the page yourself first, and the snippet skips
straight to the EDIT/paste steps.

Every step it can't do it names, so you do that one by hand and re-run the
snippet; the later steps still run. The two cases worth knowing: more than one
Code Block on the page, or a sidebar title that matches more than one row
(*Media* and *Blog* each appear twice — under Main Navigation and Not Linked).

### 2. GitHub Pages sub-sites

Everything under a sub-directory with its own `index.html` is served directly
from GitHub Pages at `https://hawaii-appleseed.github.io/Hawaii-Appleseed-website/<dir>/`,
and embedded into or linked from Squarespace. These deploy automatically on
push to `main` via `deploy.yml` (a plain upload — **no build step**).

---

## Root pages → live URLs

Canonical mapping lives in `INTERNAL_LINK_MAP` in
[`scripts/build_squarespace.py`](scripts/build_squarespace.py) — if you change a
slug, change it there.

| Source file | Live URL |
| --- | --- |
| `index.html` | `/` |
| `issues.html` | `/issues` |
| `our-mission.html` | `/our-mission` |
| `our-story.html` | `/our-history` |
| `our-team.html` | `/our-team` |
| `board-of-directors.html` | `/board-of-directors` |
| `publications.html` | `/publications` |
| `in-the-news.html` | `/in-the-news` |
| `blog.html` | `/blog` |
| `support.html` | `/support` |
| `taxes-budget.html` | `/taxes-budget` |
| `food-security.html` | `/food-equity` |
| `housing.html` | `/affordable-housing` |
| `transportation.html` | `/transportation-equity` |
| `wages-labor.html` | `/wages-labor` |

Note the several places where **filename ≠ slug** (`our-story` → `/our-history`,
`food-security` → `/food-equity`).

`our-mission-light.html` and `our-story-light.html` are light-background
**variants** of those two pages — use one or the other, not both.

The five issue deep-dives (`taxes-budget`, `housing`, `food-security`,
`transportation`, `wages-labor`) share a mandatory common structure — see
CLAUDE.md before making any structural change to one of them.

---

## Directories

| Path | What it is |
| --- | --- |
| `assets/` | Shared images, fonts, `okina.css`. Referenced by absolute Pages URLs after the Squarespace build. |
| `writing-bot/` | RAG writing assistant + **the corpus** (testimony, blog posts, publications) that Content Search indexes. See its [README](writing-bot/README.md). Content Search itself moved to `Hawaii-Appleseed/staff-updates-internal` (`content-search/`) 2026-08-29 — this repo builds its data bundle but no longer serves the app. |
| `media-watch/` | Output and search terms for the daily press monitor (`scripts/media_watch.py`, run by `media-watch.yml`). `config.json` is hand-edited (queries, outlet feeds, work terms); `mentions.json` and `latest.md` are generated. See "Media watch" below. |
| `tax-fairness/` | Tax Fairness Coalition sub-site (`/tax-fairness/`). Formerly its own repo. |
| `tax-timeline/` | Hawaiʻi tax history timeline (`/tax-timeline/`). |
| `millionaire-report/` | Millionaire tax report page (`/millionaire-report/`). |
| `ufsm/` | Universal Free School Meals dashboard (`/ufsm/`). |
| `rxkids/` | RxKids program page (`/rxkids/`). |
| `snap-medicaid-timeline/` | SNAP/Medicaid federal-cuts timeline (`/snap-medicaid-timeline/`). |
| `video-hero/` | Squarespace hero-video injection snippet. |
| `preview/` | Scratch preview page — not a production surface. |
| `scripts/` | Build + sync scripts (see below). |
| `squarespace-ready/` | **Generated.** Paste-ready output of `build_squarespace.py`. |
| `.github/workflows/` | Automation (see below). |

`ufsm`, `tax-fairness`, and `rxkids` are listed in `PAGES_SUBSITES` in the build
script: links to them get absolutized to the Pages host, because a bare relative
href resolves against the Squarespace slug and 404s.

---

## Automation

| Workflow | Trigger | Does |
| --- | --- | --- |
| `deploy.yml` | push to `main`, or dispatch | Uploads the whole repo to GitHub Pages. Plain upload, no build. |
| `sync-publications.yml` | nightly 22:00 UTC | Pulls blog/press/publications JSON from hiappleseed.org into `news.json` + `news-tags.json` + `publications.json`, then dispatches `deploy.yml`. |
| `refresh-corpus.yml` | Sundays 15:00 UTC (5 AM HST), or dispatch | Scrapes hiappleseed.org for new posts/publications into `writing-bot/`, then dispatches the Content Search rebuild. |
| `deploy-content-search.yml` | push touching `writing-bot/**`, or dispatch | Rebuilds the search bundle, runs the parity gate, and pushes it straight into `Hawaii-Appleseed/staff-updates-internal` (private) — nothing lands in this repo. |
| `fetch-bill-status.yml` | every 30 min (cron), or dispatch | Fetches bill RSS from capitol.hawaii.gov into `tax-fairness/data/bill-status.json`. Bill list is discovered from `data-hb`/`data-sb` attributes in the tracked pages — adding a bill is a content edit, not a workflow edit. |
| `tax-fairness-tests.yml` | PRs and pushes touching `tax-fairness/scripts/**` | Unit tests for how a bill-status refresh is folded into `bill-status.json` (a failed fetch keeps the last good data; an all-failed run leaves the file alone). |
| `chatbot-corpus.yml` | Mondays 20:00 UTC, or dispatch | Runs `chatbot/corpus_check.sh` against `main` (new reports without a topic, unbacked figures in the assistant's positions, tests, links, how stale the deployed assistant is) and keeps one `chatbot-drift` issue open while it fails. Deploys nothing. |
| `chatbot-live-eval.yml` | nightly 09:30 UTC, or dispatch | Runs every chatbot golden case through the real model and keeps one `chatbot-eval` issue open while any fails. Does nothing until the `ANTHROPIC_API_KEY` secret exists. |
| `site-drift.yml` | nightly 23:40 UTC, or dispatch | Checks the **published** site against this repo: every live page still carries its `squarespace-ready/` payload, every `github.io` URL those pages reference still resolves, and `publications.json` / `news.json` on Pages still fetch and parse. Fails loudly; `triage.yml` turns that into an issue plus an ntfy push. Checks and rationale in `scripts/check-live-site.py`. |
| `media-watch.yml` | 4×/day, or dispatch (`days: 30` backfills) | Finds news stories that mention Hawaiʻi Appleseed, its work or its staff and are not on `/in-the-news` yet. Commits `media-watch/mentions.json`, opens a `media-watch` issue with the digest (GitHub emails everyone watching the repo) — only when there is something new. See "Media watch" below. |
| `canary.yml` | hourly, or dispatch | Watches the other scheduled workflows for a **silently dropped trigger**. Opens/updates a `canary-alert` issue and fails when one goes quiet; comments and auto-closes when it recovers. |

**None of this depends on a personal machine** — the whole chain runs in Actions.

> **Gotcha that bit us repeatedly:** a push made with the default `GITHUB_TOKEN`
> does **not** fire another workflow's `on: push` (GitHub's recursion guard).
> Every workflow above that needs a downstream job dispatches it explicitly with
> `gh workflow run`. If you add automation that must trigger a deploy, do the same.

### Why `canary.yml` exists

GitHub Actions sometimes **fails to fire a cron trigger at all** (it did on
2026-08-26, dropping a `sync-publications.yml` run and stalling
`fetch-bill-status.yml` for hours). When that happens no run object is ever
created — and GitHub's only built-in notification is "a *run* failed," so a
dropped trigger is completely silent. The symptom is stale content on the live
site with a green Actions tab.

The canary closes that gap by checking each watched workflow's **last-run age**
against a threshold, alerting via an issue plus a real job failure (which *does*
notify).

Thresholds are calibrated off **observed** gaps, not the cron's stated interval.
`fetch-bill-status.yml` says "every 30 minutes" but real-world gaps of 50–82 min
are routine on a perfectly healthy day, so a naive 35-min threshold would alert
constantly on nothing. If you add a workflow to the canary, measure its actual
cadence first and leave generous headroom.

A workflow that has **never run** reads the same as one that stopped running:
the check finds no run object and reports it quiet. So dispatch a newly added
workflow once by hand before or just after wiring it into the canary, or the
first alert you get will be about nothing.

### Why `site-drift.yml` exists

Everything above watches the **pipeline**. Nothing watched the far end of it,
and the far end is where it broke. When the repo moved to the Hawaii-Appleseed
org on 2026-08-11, GitHub Pages stopped serving the old `dtomkatsu.github.io`
URLs — Pages does not follow the repo-transfer redirect — and every such URL
already baked into a page pasted into Squarespace went dead. Broken images got
noticed. The broken `publications.json` did not: the homepage's Latest section
answers a failed fetch with a line of prose that reads like ordinary copy, so it
showed no research at all for weeks, with every workflow green the whole time.

The check asks whether the URLs on the live pages resolve, rather than knowing
which host is bad, so the next host move is caught the day it happens.

**It can't catch its own dropped trigger** — no in-repo monitor can. That needs an
external pinger, which we've deliberately not built.

---

## Media watch

`In the News` (`news.json`, 625 items) is curated by hand in Squarespace, so it only
holds coverage somebody already noticed. `scripts/media_watch.py` looks for the rest:
stories that mention Hawaiʻi Appleseed, its work (`work_terms` in the config), or a
staff member, that are not on that page yet.

Four stages, because each has a blind spot the others cover (`--only engines,feeds,search,podcasts`
picks some):

- **`engines`: news search** (Google News and Bing News RSS) for the org name, the
  coalition, and each staff name. Fast, but the engines index headline and lede, not
  the story, so they miss "said Devin Thomas of Hawaiʻi Appleseed" in paragraph nine,
  and they do not index some outlets at all (the Star-Advertiser's op-eds, Maui Now).
- **`feeds`: the outlets' own feeds** (`outlet_feeds`, 27 of them: the daily papers and
  TV stations, HPR including *The Conversation*, Aloha State Daily, Kauaʻi Now, Honolulu
  Magazine, Streetsblog, Stateline and others, plus three YouTube channels judged on
  their video descriptions). Every new story is fetched and read in full, once. **This
  is what guarantees a new story is seen**, at any outlet whose feed reaches back
  further than the gap between runs. The list was chosen from where In the News's own
  126 stories of the last two years came from. The run report names any outlet whose
  pages would not load, so a blind outlet shows up as blind rather than as quiet.
- **`search`: each outlet's own search** (`outlet_search`, 19 outlets). Full text and
  years deep, so it does not care how shallow a feed is, and it works where an outlet
  bot-walls its article pages (KHON2's pages are blocked; its WordPress REST search is
  not). Three drivers: `wp-rest` (WordPress REST, the best: the reply carries the whole
  article, and each staff name is searched too), `blox-rss` (KITV) and `html` (a
  site-search page: Star-Advertiser, HPR and a few small ones).
  **`html` is best-effort.** Its results are relevance-ordered, Star-Advertiser stems
  the term (its "Appleseed" also returns Apple iPhone stories), pagination differs per
  site (`page_url`), and Star-Advertiser's REST API is locked. Use it for depth and
  redundancy, not as a guarantee.
- **`podcasts`: Apple's podcast directory**, which matches episode descriptions. It
  finds a guest introduced as "…of Hawaiʻi Appleseed" and correctly ignores Oklahoma,
  Georgia and Texas Appleseed. Audio is not transcribed.
- **Google Alerts** (`alert_feeds`, or the `MEDIA_WATCH_ALERT_FEEDS` secret): the only
  source that searches the whole web, national outlets included, so it finds outlets
  nobody listed. Five alerts have run since 2026-10-21, on the org Google account
  (Region: Any, How many: All results, Deliver to: RSS feed): `"Hawaii Appleseed"`;
  `"Appleseed Center for Law and Economic Justice" Hawaii`; `"Hawaii Tax Fairness
  Coalition"`; and two staff alerts, the six names that are rarely ambiguous plus
  Appleseed/Hawaii/Honolulu, and the six `staff_ambiguous` names plus Appleseed. **The
  staff alerts hold names, not the team page**: when `our-team.html` changes, edit them
  at google.com/alerts. To add one, create an alert, set *Deliver to* to *RSS feed*, and
  add the link to the secret, one per line. It is a secret and not config because the
  URL embeds the owner's Google account id and this repo is public; a failing alert feed
  never prints it. An alert only holds stories published after it was made, so it
  cannot backfill; the other stages cover the back catalogue. Its stories join the
  same digest, issue and Slack post as the rest.
  Google has matched the phrase somewhere in the page; this script reads the page to
  confirm, and keeps the story as an unchecked match if the page will not load.

**What has been measured.** Against the 126 stories on In the News from the last two
years, the reader recognises **119 of the 125 whose pages it can read**; the misses are
two KITV TV segments that name no one in text, and four pages it cannot fetch (KHON2,
YouTube, Tax Notes, honolulu.gov: bot walls and a slow government server, none of which
this script tries to disguise itself past). Watched outlets covered 88% of those 126,
and the outlets added since cover 96%.

`search` was tested on its own over twelve months against the 57 curated stories on
outlets it can search: **54%** with one page of `html` results, **64%** with a few pages,
**82% (47 of 57)** with `--deep`. The ten it still misses each have a cause and none is
a bug: four are staff-written Civil Beat op-eds (the byline and bio are metadata, not
text; the feed stage reads the whole page, bio included, and does catch them), three are
Aloha State Daily (only the first page of its search is read; the `/page/2/` URL that
works on other WordPress sites 404s there and no other pagination was found), two are KITV (a TV segment that never says
the name, and a quote that never says the org) and one is an HPR story that quotes a
staff member without naming the org. So the inventory count is a floor, and the daily
guarantee comes from the feeds. Text cannot see a TV or radio segment that never says
the name, and **YouTube captions are not available** (the caption tracks exist but the
download needs a proof-of-origin token). Catching those takes a paid broadcast-monitoring
service.

Staff names are read from `our-team.html` on every run, so the watch follows the team
page. **Confidence** is what keeps it honest, and it is asymmetric on purpose:

- `high` names the org. `medium` is Appleseed with a Hawaiʻi word within ~150
  characters, a staff name beside Appleseed, or a work term.
- A staff name **without** the org is where the noise is, so it depends on how
  ambiguous the name is. A distinctive name (Genevieve Mumma, Abbey Seitz) with Hawaiʻi
  and policy context is `medium`, marked "the text does not name Appleseed". A common
  one (`staff_ambiguous`: Will White, Devin Thomas, Christy MacPherson, Will Caron…)
  needs a job title beside it (`role_cues`), because a namesake looks exactly like it:
  Civil Beat's candidate Q&A for a *Christy MacPherson* running for the state Senate,
  or "Will White House officials". Otherwise it is `low`, which earns a page read for
  the org name (a byline bio has it) and is **never written down** if the page does
  not back it.
- Columns that carry a staff name as the title prefix ("Will Caron: Artful Dodgers",
  weekly at Civil Beat) are listed apart, under "Written by staff".
- `ignore_titles` (regexes on the headline) drops a story outright. The defaults are
  `Candidate Q&A` and `^\d{4} Election:`: an election guide lists every candidate, so a
  staff member who ran appears on six rivals' pages as well as their own, and a *public*
  digest is the wrong place for that. It is a title filter and not a smarter one on
  purpose: a filter on words like "ballot" or "campaign" would also hide Appleseed's own
  ballot-question work. Coverage of a candidacy that has no such title (a primary town
  hall, a profile of a challenger) still gets through; mark it `status: ignore` in
  `mentions.json`, or add a pattern. Set the list to `[]` to see everything.

Each story is checked against `news.json`'s `press` items by URL and by headline, so
the digest lists only what is missing. Stories from our own domains are ignored.

**The repo is public** and Pages serves the whole tree, so `mentions.json`, the digest
and the `media-watch` issues are public too. Only public news links go in them.

Things that will bite you:

- **Nothing here posts to In the News.** That collection lives in Squarespace; adding
  a story is a person's job. Set a story's `status` to `ignore` in `mentions.json` to
  stop it resurfacing (the script never overwrites `status`).
- **The "already read" list is in the Actions cache, not the repo**
  (`media-watch/.cache/`, gitignored). Losing it costs one re-read of the last three
  days' stories, not duplicate alerts — `mentions.json` is what prevents those.
- **It runs four times a day** because a feed holds only the latest 10–50 stories,
  and Maui Now and Hawaii News Now only about six hours' worth: their config asks for
  three pages (`pages: 3`) and `size=100`, which reach back about 26 and 63 hours.
  A new busy outlet needs the same check — compare its newest and oldest item.
  It is idempotent: run it twice in a row and the second finds nothing new.
- **A read cap (600 stories a run)** keeps a first run bounded. Stories past it are
  left for the next run, not marked read.
- **"Appleseed" must be near a Hawaiʻi word** (within ~150 characters) on a full
  article, so a national piece that names Texas Appleseed and, elsewhere, Hawaiʻi does
  not count.
- **Outlet search can break silently, so it is made to say so.** An `html` outlet whose
  results page mentions the term many times but yields no headline link prints a
  warning ("its markup may have changed"); a failing outlet is named in the run log
  with the status, `Retry-After` and the first words of the reply. Maui Now's search
  takes ~30 s a query, so it has a longer `timeout` and skips the per-staff searches.
- **An inventory** is one command and touches no state:
  `python3 scripts/media_watch.py --only search,podcasts --days 365 --deep --report inventory.md`
  lists everything found, split into what In the News lacks, what it already has, and
  the staff-written columns. `--deep` reads each `html` outlet's `pages_deep` result
  pages (20 for Star-Advertiser and HPR): their results are relevance-ordered, so a
  story that names Appleseed once, in paragraph nine, sits on page 10 or 14. A daily
  run does not need that depth because a feed sees every new story. Treat an
  inventory's count as a **floor**, not a total.
- **A source that answers nothing fails the job, after saving what the others found.**
  If every feed, every outlet search, or every podcast query fails (outlets blocking
  the runner's IP looks, in the digest, exactly like a quiet news day), the script
  writes `dead=<stages>` to `$GITHUB_OUTPUT` and prints an `::error::`; the workflow's
  last step then fails, which is what makes `triage.yml` open an issue. One failing
  outlet is only a warning.
- **Google's opaque article links** are resolved with an undocumented call
  (`resolve_google`). If Google changes it, links stay opaque (they still redirect
  for a person) and URL matching against In the News falls back to headline matching.
- GDELT is deliberately not a source: from a shared CI IP its rate limiter answers
  with a plain-text notice that reads as "zero results". See
  `Legislative-Research-Tool/testimony/media.py`.
- After first adding `media-watch.yml`, dispatch it once by hand: `canary.yml` reports
  it stale until it has run at least once.

Tests: `python3 scripts/test_media_watch.py` (offline; also run first by the workflow).

---

## Generated files — do not hand-edit

Edits to these are silently overwritten on the next run.

| Path | Regenerated by |
| --- | --- |
| `squarespace-ready/**` | `scripts/build_squarespace.py` |
| `news.json` | `sync-publications.yml` (nightly) |
| `news-tags.json` | `sync-publications.yml` (nightly) — the Squarespace tags for `news.json`, keyed by item id |
| `publications.json` | `sync-publications.yml` (nightly) |
| `media-watch/mentions.json`, `media-watch/latest.md` | `media-watch.yml` — except each story's `status`, which staff may set by hand |
| `writing-bot/blog-posts/`, `writing-bot/publications/` | `refresh-corpus.yml` (weekly scrape) |

To change what lands in these, change the generator — not the output.

---

## Common tasks

```bash
# Rebuild the paste-ready Squarespace blobs after editing a root page
python3 scripts/build_squarespace.py

# Refresh blog/press data by hand (normally nightly in CI)
python3 scripts/sync-news.py

# See what the press monitor would find, writing nothing (add --days 30 to look back)
python3 scripts/media_watch.py --dry-run

# Force a Content Search rebuild (e.g. after a model change)
gh workflow run deploy-content-search.yml --ref main

# Pull in new hiappleseed.org content now instead of waiting for Sunday
gh workflow run refresh-corpus.yml --ref main

# Deploy (normally automatic on push)
gh workflow run deploy.yml --ref main
```

> Never `gh run rerun` a failed Pages deploy — it fails with a duplicate-artifact
> error. Start a fresh run with `gh workflow run deploy.yml` instead.
