# YETI Rambler 26 oz bumper band: TPU, with "Kuraara" — v0.0

A 60 mm tall TPU band that stretches round the middle of a YETI Rambler 26 oz bottle (Chug cap), with "Kuraara" raised on the side. Status: **v0.0, choosing a font; nothing modelled yet.** 1 Dec 2026.

## Request (verbatim)

1 Dec 2026, 15:31:

> Can you design me a bumper to go around the middle of the bottle with “Kuraara” embossed on the side.
> Go with 6cm high and show me some possible fonts first. Not the bubble type fonts used on the kids ones

Attached: one photo, kept in `img/photos/`. `20261201_072901_label` is the bottle's barcode label: *RAMBLER 26 OZ BOTTLE CHUG GS9501-1, BLACK*.

Printer: Prusa i3 MK3S+. Project preference: functional over pretty, faster over perfect; TPU first.

## Bottle

| | Value | Source |
|---|---|---|
| Model | YETI Rambler 26 oz Bottle, Chug cap, black (GS9501-1) | label photo |
| Body diameter | **~86 mm** (3⅜") | retailer listings (REI, Dick's): 3 3/8" wide. **To measure** with calipers at the middle, where the band sits |
| Height | ~260–280 mm with cap | retailer listings |

The fit depends on the real diameter (a stretch fit, a fraction of a millimetre smaller than the bottle), so the listed 86 is only for laying out the fonts.

## Font options

![font options](img/font_options.png)

Each font is scaled so "Kuraara" is about 95 mm long. That's about 127° round the bottle, which is roughly what you can read from one side. Capitals are capped at 30 mm, and the cap height is centred on the 60 mm band. None of these are rounded bubble fonts. All of them are free fonts from Google Fonts (SIL OFL or Apache 2.0), bundled in `fonts/` with their licences.

| # | Font | Style | Capitals at 95 mm long | Thinnest stroke |
|---|---|---|---|---|
| 1 | Alfa Slab One | heavy slab serif | 17 mm | 2.2 mm |
| 2 | Roboto Slab Black | cleaner slab serif | 18 mm | 2.0 mm |
| 3 | Archivo Black | heavy grotesque sans | 15 mm | 2.1 mm |
| 4 | Montserrat Black | wide geometric sans | 17 mm | 2.6 mm |
| 5 | Oswald Bold | condensed sans | 26 mm | 1.9 mm |
| 6 | Bebas Neue | tall condensed capitals (no lower case) | 24 mm | 3.2 mm |
| 7 | Russo One | squared, technical | 18 mm | 2.7 mm |
| 8 | Black Ops One | stencil, military | 14 mm | 4.2 mm |
| 9 | Permanent Marker | hand-lettered marker (capitals only) | 17 mm | 2.1 mm |
| 10 | Kaushan Script | brush script | 24 mm | **0.9 mm: too thin for raised TPU** |

Thinnest stroke is the narrowest part of any letter, estimated by shrinking the outline until a letter splits. Anything over ~1.5 mm prints cleanly as raised TPU at 0.45 mm line width.

Regenerate: `python3 font_sheet.py` (options: `--name`, `--len`, `--cap-max`, `--bottle-d`, `--band-h`). It draws OpenSCAD's own outlines, so what's on the sheet is what would be extruded. Roboto Slab, Oswald and Montserrat come from variable fonts; the bundled files are static instances made with `fonttools varLib.instancer` (wght 900 / 700 / 900), because OpenSCAD 2021 can't pick a weight from a variable font.

## Plan once the font is picked

- A plain TPU sleeve, 60 mm tall, open at both ends, stretch fit on the body. It's the same method as `smiggle-bottle-bumper` v0.1, which printed well: about 1 % undersize bore, normal 2-perimeter slicing, name raised 0.8 mm and wrapped round the wall.
- Printed standing up: no supports, no overhangs except the undersides of the letters.
- Chamfers top and bottom, for elephant foot and a lead-in when sliding it on.

## Open questions

- **Font**: pick from the sheet.
- **Diameter at the middle**: calipers, please (the band's fit depends on it).
- **Height on the bottle**: centred on the middle of the body, or a set distance up from the base?

## Files

| File | Purpose |
|---|---|
| `font_sheet.py` | renders `img/font_options.png` from the bundled fonts |
| `fonts/` | the ten fonts + licences |
| `img/photos/` | the label photo from the request |
