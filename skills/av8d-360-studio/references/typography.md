# Typography and caption cards

Read this before putting any words on screen: titles, location tags, narrating pop-up cards, end lines. The scripts are `scripts/fetch_fonts.py` (download the open-source fonts, sha256-checked) and `scripts/caption_cards.py` (render animated cards over a finished cut).

## Ask first, every video

Text style and font pair are asked in the brief of **every** video, never carried over silently from the last one: the user's videos range across many moods, and the right type changes with them. Show the options as a picture (the styles below rendered on 2-3 real frames of this footage, plus a font sheet), recommend one, and let the user pick. Then write the copy and show it in full before the long render.

## Card styles

| Key | Style | Looks like | Use for |
|---|---|---|---|
| A | Handwritten note + arrow | handwriting 6-8 % of frame height, arrow drawn to a person, write-on 0.5-1 s | playful callouts: pointing at a friend, a reaction |
| B | Typewriter line | monospace + body font 4 %, lower left, letters 2-3 frames each, block cursor | inner monologue, time stamps |
| C | Minimal location tag (`tag`) | thin vertical rule, condensed caps title 5 %, small sub line 2.7 %, lower left; rule grows 0.3 s, text slides 2 % and fades in 0.45 s, out 0.4 s | arriving somewhere, a chapter change, place + time |
| D | Sticker pop | bold rounded type on a white rounded box, pop 110 % to 100 % in 0.2 s | upbeat vlogs, jokes, shorts |
| E | Cinematic wide tracking (`cinema`) | small (zh 3.6 %, en 2.6 %), no box, wide letter-spacing that keeps opening slowly while on screen, fade in 0.8 s, out 0.6 s | moods, ending lines, quiet moments |
| F | Variety double stroke | rounded bold with two outlines, saturated colours, bottom centre | comic commentary, loud reactions |

`caption_cards.py` implements C (`tag`) and E (`cinema`); A, B, D and F are still built per project (PIL frames, see the preview pattern in `effects_filters.md`).

Defaults that worked on a night ride: C + E only, 7-8 cards in about 66 s, one card at a time, each 1.7-4.5 s.

## Writing the copy

- Do not caption what the picture already says ("he waves goodbye" over a wave). Say the feeling, the subtext or the unseen fact: "two flashes means goodbye", "text me when you get home", "no words, same speed".
- One idea per card; Chinese line first, a short English echo under it in condensed caps.
- Facts on cards (time, place) must come from the footage or file metadata: clock time from the file name plus the offset, place from a road sign that is in the shot. Never invent a place or a time.
- Keep the user's own suggested lines when they give some.

## Placement

- Put the words in negative space: night sky, a plain wall, empty road. In rider footage the bottom centre is usually the helmet, so `cinema` cards go to `top`; check every card on a still before encoding.
- If a lamp or flare sits where the text goes, move the card (`tl`, `tr`) rather than darkening the picture.
- Soft shadow only (blurred alpha of the text, about 65 % opacity); no boxes for E and C.
- Text is no smaller than 2.4 % of frame height so it reads on a phone.

## Reference: film end-title restraint

Source: the closing of *Spider-Man: Brand New Day* (2026). Its end titles were designed by Signal Studios. The first part of the credits plays over a montage of ordinary New York street corners in golden light. Reviews and makers of homages describe it as plain type with no flashy title animation. The exact typeface was not published, and what is written here comes from coverage of the film, not frame analysis. Principles taken from it:

1. Let the picture lead: small, light, unboxed type.
2. One line per card, short; end on a single quiet line rather than a list.
3. One family pair and two sizes for the whole film; wide tracking only for display lines.
4. Hold at least as long as two readings (about 2-3 s), with fades of 0.3-0.8 s.
5. Framing: ordinary corners and everyday people, not only landmarks, make the closing feel like a letter to the place; when shooting, leave one side of the frame empty (sky or wall) so a line can sit there.

## Fonts

All fonts are open source (SIL OFL 1.1, Permanent Marker Apache 2.0) and listed with pinned URLs and sha256 in `fonts/catalog.json`. They are downloaded on demand into `AV8D_FONT_DIR` (default `~/.cache/av8d/fonts`), never committed.

```
python scripts/fetch_fonts.py --list
python scripts/fetch_fonts.py cinematic          # a pair id, font ids, or all
```

| Pair id | Chinese | Latin | Mood |
|---|---|---|---|
| `cinematic` | Noto Serif TC | Bebas Neue | restrained, film end-title |
| `warm-hand` | Iansui (handwritten kai) | Caveat | warm notes |
| `clean-modern` | Noto Sans TC | Inter | clean, informative |
| `playful` | jf open huninn (rounded) | Montserrat | sticker pop |

Other fonts in the catalog: Oswald, Barlow Condensed Bold, Permanent Marker, Courier Prime.

Notes:
- All Chinese faces in the catalog use Taiwan (Traditional) glyph forms. LXGW WenKai TC was left out on purpose: it uses inherited forms (for example 眞 for 真) that differ from the Taiwan standard. Chiron Hei/Sung HK follow the Hong Kong standard.
- Several files are variable fonts. `caption_cards.py` sets the weight axis through Pillow (`zh_weight`, `en_weight`). ffmpeg `drawtext` draws only the default instance of a variable font and only face 0 of a TTC/OTC, so cut a static instance first or render with Pillow.
- `drawtext` has no glyph fallback: a Latin font shows boxes for Chinese. `caption_cards.py` renders each line with its own font and refuses to run if any glyph is missing.
- In Chromium renders, wait for `document.fonts.ready` before capturing, and subset large CJK fonts (`pyftsubset`) to the glyphs the cards use.

## caption_cards.py

```
python scripts/caption_cards.py --input cut.mp4 --spec cards.json --stills 16.5,51.5 --stills-dir stills   # check placement first
python scripts/caption_cards.py --input cut.mp4 --spec cards.json --output cut_cards.mp4
```

Spec:

```json
{
  "fonts": {"zh": "noto-serif-tc", "en": "bebas-neue"},
  "zh_weight": 600,
  "shadow": 170,
  "cards": [
    {"style": "cinema", "pos": "top", "t0": 54.0, "t1": 58.6, "zh": "...", "en": "NO WORDS, SAME SPEED"},
    {"style": "tag", "pos": "bl", "t0": 59.6, "t1": 62.5, "title": "PLACE", "sub": "01:13  ..."}
  ]
}
```

- `pos`: `top`, `center`, `bottom`, `tl`, `tr`, `bl`, `br`. Optional per card: `zh_scale`, `en_scale`, `title_scale`, `sub_scale`, `opacity`.
- Checks before rendering: cards at least 1.0 s, no overlaps, inside the video, no missing glyphs.
- Re-encodes video with libx265 (CRF 16, `hvc1` tag) and copies the audio. Run it on the cut before the final music remux, or on the final file, and then repeat the step 7 checks (stills at every card, loudness unchanged).
