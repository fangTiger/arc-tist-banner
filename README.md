# The Global Arcade

**A reusable X/Twitter header for the Arc community — and a one-file tool that lets any member make it their own.**

[**→ Open the generator**](https://YOUR-USERNAME.github.io/arc-tist-banner/) · no account, no design software, no network calls.

![The banner](banner-1500x500.png)

---

## The idea

Arc's official icon **is an arch**. Its community members are called
**Architects**. Its regional groups are called **Chapters**. The contest brief
asks for "architectural / blueprint / builder-inspired concepts". All of it
points at the same metaphor.

So the banner is one continuous **arcade**: every arch is a Chapter, and beneath
each arch stand Architects from that region — sharing a laptop, mid high-five,
walking in with a rolled blueprint. Each keystone is a node, and the nodes link
into a network carrying light between Chapters. **The arcade speaks to the
community; the network speaks to Arc.**

The sky runs left to right from night through dawn into day, moon over one end
and sun over the other. Somewhere in the world, a Chapter is always awake.

### The first arch is empty on purpose

X overlays your profile picture on the **lower-left corner** of every header.
Most designs lose artwork to that circle. This one is built around it: set the
banner as your header and **your own avatar lands inside the empty arch**. You
become the next Architect in the arcade — with no editing at all.

![Preview on an X profile](preview-on-x.png)

### The light is left on for you

That first gateway stands on the darkest edge of the picture, yet it is the only
arch lit from within — warm light pooling at the threshold, in the same hue as
the sun rising at the far end. Every other Chapter is already building in its own
time zone. The light is kept on for whoever hasn't arrived yet.

---

## Using the generator

### 1. Open it

[Open the tool](https://YOUR-USERNAME.github.io/arc-tist-banner/) in any browser,
or download `index.html` and double-click it. Everything — artwork, fonts,
country data — is embedded in that single file, so it works completely offline.

It opens in **Banner** mode: compose the 1500×500 artwork first, preview it on a
profile afterwards.

![The generator](docs/images/tool-overview.png)

### 2. Build your Chapters

![The Chapter editor](docs/images/tool-editor.png)

The **Global Chapters** section is where the banner is actually composed.

- **Presets** — `GLOBAL`, `AFRICA`, `APAC`, `LATAM` give you a starting lineup.
  Applying one creates ordinary editable Chapters; nothing is locked.
- **Chapter tabs** (`01`–`04`) — select which Chapter you are editing.
  Use `← LEFT` / `RIGHT →` to reorder, `+ ADD GROUP` and `REMOVE` to change how
  many arches there are. **1 to 6 Chapters** are supported, and the arcade
  re-spaces itself every time.
- **Primary / Partner country** — searchable dropdowns. Picking a country fills
  in its flag and suggests its city.
- **City / Chapter label** — the text under the arch. Edit it freely; pair two
  cities with a `·` if the Chapter spans both.
- **Skyline silhouette** — the city outline standing behind the figures inside
  that arch.
- **Cast mode** — how the Chapter is populated:
  - **Ensemble** (default) — one interacting group: a laptop collaboration, a
    high-five, an arrival with a blueprint, a shared tablet.
  - **Custom** — cast the arch yourself with one or two individual figures.
    Editing any person switches the Chapter to Custom automatically; a
    **Use ensemble** control puts it back.

Every figure is fitted to its arch by solving the arch curve, so a raised arm or
an outstretched high-five never breaks through the arch line, at any Chapter count.

### 3. Preview it on a profile

Switch to **Preview on X** to see the banner as a real profile page: the avatar
circle straddling the lower-left corner, your display name, handle and bio.

![Preview on X mode](docs/images/tool-preview-on-x.png)

Upload your own avatar to check the fit. The panel offers **zoom** and
**left/right · up/down** nudges, because real avatars are cropped very differently.

> **Your avatar is preview-only.** The downloaded banner PNG never contains it —
> X adds your real avatar itself, and baking one in would produce two.

### 4. Download

- **Download banner · 1500×500** — the artwork itself. This is the file you set
  as your X header.
- **Download preview image** — the simulated profile, for sharing a post about it.

---

## What you can customise

| Layer | What changes | How |
|---|---|---|
| 0 | Your avatar enters the gateway | **Nothing to do** — just set the banner as your header |
| 1 | Countries, city labels, skylines | Dropdowns in the Chapter editor |
| 2 | Cast of each Chapter | Ensemble, or one/two figures you pick |
| 3 | Number of Chapters (1–6) and their order | Add, remove, reorder inline |
| 4 | Every graphic element | `src/build_banner.py` + the SVG source |

The same template, three different line-ups:

![Regional variants](docs/images/variants-sheet.png)

---

## Brand compliance

- The Arc wordmark is used **verbatim** — scaled and positioned only, never
  recoloured, distorted or redrawn.
- Every arch, **including the first gateway, is original artwork**: a catenary
  curve generated by `src/build_banner.py`. It borrows the official icon's 0.96
  proportion so the family resemblance is there, but carries none of the mark's
  signature geometry — in particular it has no notch inside the shaft. The mark
  is never recoloured, stroked, or used as a container shape.
- A **compliance regression test** in `tests/test_banner_refined.py` fails the
  build if the official mark is ever wired back in as artwork.
- Brand colours come from official sources: navy `#1B3158`, sky `#ACC6E9`,
  mist `#CDDDF2`.

The Arc logo in `src/assets/` remains the property of Circle and is included
solely to build this community entry.

## AI disclosure

The illustrated figures and the city skyline silhouettes were generated with an
AI image model (OpenAI gpt-image) and then hand-composited. All layout, geometry,
typography, the arch system and the curve-fitting that places each group inside
its arch were authored directly in SVG/Python.

---

## Repository layout

```
index.html            the generator — single file, fully offline
banner-1500x500.png   the banner
preview-on-x.png      how it lands on a profile
banner-editable.svg   editable vector source, figures embedded
variants/             the same template with other Chapters
docs/images/          screenshots used in this README
src/
  build_banner.py     the generator that produces the artwork
  build_mockup.py     renders the X profile mockup
  presets/            Chapter presets
  assets/             figure groups, skylines, official Arc marks
tests/                behaviour and brand-compliance tests
webtool/assets/       background templates the tool inlines
```

## Running it locally

```bash
# regenerate the banner
python3 src/build_banner.py --arc-relay-gate --name my-banner

# use a different Chapter line-up
python3 src/build_banner.py --arc-relay-gate --chapters src/presets/apac.json --name apac

# render the X profile mockup with your own avatar
python3 src/build_mockup.py my-banner.png \
  --avatar /path/to/avatar.jpg \
  --display-name "Your Name" \
  --handle "@yourhandle" \
  --name my-mockup

# run the tests, including the brand-compliance check
python3 -m pytest tests/ -q
```

Requires Python 3.10+, Pillow, and Google Chrome (used headlessly to rasterise
the SVG).
