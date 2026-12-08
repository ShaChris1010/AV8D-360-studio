# Editing grammar for 360 / action-camera edits

Measured and practical rules for deciding **what to cut where**. Numbers marked *measured* come from frame-level analysis of two camera-app "AI auto edit" outputs (one 19 s, one 129 s, 128 BPM template music); treat them as a starting point, not law.

## 1. Rhythm

| Rule | Value | Source |
|---|---|---|
| Base shot length | ~1 bar of the music (about 4 beats). At 128 BPM that is ~1.9 s. | measured (median 1.87-1.90 s) |
| Long shots | multiples of a bar (2 bars ~3.8 s; rare 5-bar shots for a showcase moment). | measured |
| Variation | Do **not** keep every shot the same length. Uniform 2-3 s shots is the strongest "made by a machine" tell. Mix 0.8-1.2 s punches, 2-bar holds and an occasional long take. | review experience |
| Visual change | Some visible change (cut, reframe move, caption, speed change) every 2-4 s in short-form. A 75 s piece needs ~20-30 "events", not more. | style heuristic only (no platform or research source sets a number; feature films average under 4 s per shot since 2000 - Cutting et al. 2011) |
| Cold open | First 1-2 s must hook: strongest image, motion or a question. Cold opens of 8-10 s work for long-form vlogs if the music fades in rather than hard-starts. | Higgsfield viral-preset guidance; review experience |
| Chronology | Keep real-time order by default; a hook from later in the day may open the film. | measured (90%+ in order) |
| Music | Align titles, chapter joints and accent events to the music's sections and bar lines; inside a section, cuts follow the action, not every beat. If the music fades, never hard-cut it. | review experience; section-level alignment measured on anime sequences, 2026-11 |

## 2. Transition mix

| Transition | Typical length | How often | Notes |
|---|---|---|---|
| Hard cut | 0 | the default (80%+ of cuts in long edits) | Never apologize for hard cuts. |
| Whip pan | 0.15-0.25 s | a few per minute in short, energetic edits | Build from yaw keyframes or a Studio panoramic transition. |
| Spin / roll | 0.25-0.45 s | short edits only | Studio panoramic "rotate"/"roll" transitions. |
| Blur / light leak / flash | 0.25-0.4 s | ~1 per minute | Use a flash effect or flash-to-black for time jumps. |
| Zoom transition | 0.1-0.2 s | ~1 per minute | Studio panoramic zoom, or FOV crash zoom. |
| Tiny-planet in / out | 1-2 s | opening and ending | Bookend the film. |
| Dissolve | 0.5-1 s | rare | Calm or emotional moments only. |

Too many transitions and sound effects in a row is the second-strongest "AI-made" tell. Prefer content (a reveal, a gesture) over a fancy wipe.

## 3. In-shot moves

| Move | Typical length | Notes (measured unless stated) |
|---|---|---|
| Push in | ~1.2 s (0.6-1.7) | covers 1/3 to all of a ~2 s shot |
| Slow pan | ~1.0-1.2 s | 6-30 deg/s, near-level pitch |
| Pan reveal | ~1.8 s | covers almost the whole shot |
| Slow orbit-like look | ~1.8 s | pan with a little roll |
| Pull out | 0.6-0.8 s | |

## 4. Tempo presets (vocabulary borrowed from AI video tools)

Use these words with the user to agree on a feel, then map them. The four names and their intent follow Higgsfield Cinema Studio's public "Tempo" control; the numbers are this project's translation into edit decisions.

| Tempo | Intent | Shot length | Transitions | Speed tricks |
|---|---|---|---|---|
| Calm | cut only after a moment has played out (drama, scenery) | 2-4 bars, long holds | hard cuts, a dissolve or two | slow push-ins |
| Dynamic | forward momentum while the viewer stays oriented (ads, music videos) | 1 bar base, 2-bar holds | hard cuts + 1 whip/zoom per ~15 s | speed ramps into key moments |
| Chaotic | cuts come sooner than expected, angles never settle (action, tension) | 0.5-1 bar | frequent whips, flashes, spins | hyperlapse bursts, crash zooms |
| Single shot | no cuts, one continuous take (reveals) | one long take | none | reframe moves carry the story |

## 5. Beat structure

Starting points from a reference 3D presentation and anime action sequences (measured 2026-11); untested in Studio on both Windows and macOS (recipe level). Full plan: `directing_grammar.md`.

| Rule | Value |
|---|---|
| Beat = delay, action, hold | Hold about 40 % of the beat (measured 0.26-0.66, median 0.42); vertical shorts about 20 % (judgment). Delay only on a chapter's first beat; the chapter's last beat holds longest. |
| Scale for live action | Move 1-2.5 s, hold 0.7-1.7 s. 24 fps anime shot lengths: widen x1.5-2 (judgment). |
| Escalation | Within a chapter each shot is faster, wider or more rolled than the last; shot length x1.14-1.71 per shot; biggest last. |
| Intensity budget | Two knobs per section, cut density and move amplitude; open one. Only the film's peak opens both, for 2-3 s. A chorus can lower the cut count and rely on a few long follows. |
| Macro alternation | Information and action sections alternate every 6-12 s; information 2-5 dB quieter; a dark, slow section before the climax; reaction shots as breathing points. |
| Flowing take plus accents | One 1-2.8 s flowing shot, then 1-2 accent cuts of 4-6 frames. The late half of a climax may chop for about 4 s, then close on one long shot. |

## 6. Format-specific

- **Vertical 9:16 short (15-60 s)**: prefer 360 clips (reframed to fill the frame) or portrait footage; a landscape flat clip in a 9:16 project is letterboxed (fit, not cropped) and has no reframe panel to fix it (observed), so warn the user or leave it out. Pick 2-4 peak moments, hook in the first second, one idea per shot. **Burst-cut limits (house rule C14)**: a fast-cut burst is 3-5 shots only, each at least half a beat (about 7-8 frames at 30 fps), at most 3 bursts per short, 8-12 s of long shots between bursts, a burst starts on a bar line or a section entry (drums come in), a teaser sticker only at a burst entrance; a fast short gets a fast, drum-heavy track (about 120-126 BPM or more) from the user's own library. Details and the sticker technique: `shorts_collage.md`. Safe zone: the only published numbers are Meta's for Reels ads - keep text and faces out of the top 14 %, bottom 35 % and 6 % at each side (on 1080x1920: ~270 px top, ~670 px bottom, ~65 px sides). TikTok publishes downloadable safe-zone overlays instead of numbers; YouTube Shorts publishes none. Using Meta's box is the conservative choice for all three.
- **Horizontal long-form (5-15 min)**: chapter structure (day / place), a recurring chapter card, room for ambience (natural sound under music in quiet moments).
- **360 deliverable (equirectangular)**: the viewer chooses the angle, so cuts should be fewer and longer (4-8 s), keep the horizon level, avoid fast roll; place text so it is readable in the default forward view. **Align the point of interest across cuts**: in VR, when the subject of the next shot sits at a different heading, viewers keep searching even after they find it (Serrano et al., SIGGRAPH 2017). Use Studio's Reorient (forward heading) per clip so each shot's subject faces the same way. **Keep flat footage out of a 360 deliverable**: Studio accepts a flat clip in a 2:1 project but letterboxes it onto the equirectangular frame, so in a headset it is a stretched flat picture (observed). If the brief requires the flat clip, say so before exporting.
- **Choosing the flat ratio** (Insta360's own guidance): 9:16 for Stories/TikTok/Shorts, 16:9 for YouTube, 1:1 (or 4:3 / 3:4) for feed posts, 2.35:1 for a cinematic look.

## 7. Self-check before export

1. Shot-length spread: P25-P75 should not be a narrow 1-s band.
2. No three flashy transitions in a row.
3. Every caption appears with its moment and leaves with it.
4. Faces and key action are not covered by text or stickers.
5. Music ends on a phrase or fades out; loudness about -14 LUFS integrated for web platforms.
6. Watermark settings checked (Studio can add its own logo watermark; turn it off if not wanted).
7. No fast whip or shake in any shot; the camera's stop-recording gesture (a quick double shake on some cameras) is trimmed from every clip tail (`house_rules.md` C08).
8. Every on-camera speaker is finished before the cut and the music ducks 8-10 dB only under the speech (C10).
9. The first version has a few transitions or effects at chapter joints or event points, not an all-hard-cut film (C15).
10. Opening highlight (if any) follows C13; closing audio fades to 0 and keeps 1 s of silence.
11. Content check on the file itself, not only numbers: contact sheet at every join (+-0.4 s), spectrogram of the mix (`selection_review.md`, C20).

## 8. Standing rulings for travel and vlog edits

These come from a reviewed multi-day trip edit (one long film, several vertical shorts) and apply to every project. The hard versions are in `house_rules.md`; this is the pacing and structure view.

| Topic | Ruling |
|---|---|
| First version | Use a few transitions and effects from the first cut: a dip to black of about 1 s at chapter joints, a film light leak, an overexposure flash. Planet and 360-flip transitions total at most 3-4 per film. A first storyboard that says "hard cuts mostly" was rejected twice (C15). |
| Cold open | Within the first 5 s give the strongest image or a hook; do not start slowly at the airport. For long-form, the user asked for **a roughly 5 s highlight of the whole film first**, then the ordinary cold open (C13): five shots of 0.5-1.5 s each, the most beautiful scenery (for example backlit foliage); no hugging or rushing-at-the-camera intimacy; end on a still wide that matches the location of the next cold open; the highlight's music follows the track's own fade (about 3.85 s), is ducked about 4 dB while the cold open starts and ends with 0.6 s of equal-power fade, never a 1-s linear drop and never crossfaded with the main track of the same song. This is the "more explosive opening" ruling. |
| Chapter structure | Place card, establishing wide, people in action, details (food, signs), reaction shot. Day-and-night versions of one location: a day-to-night transition. |
| Shot length with no action or speech | 4-6 s. A 360 look-around no longer than about 8 s. A camera-moving, subject-still insert (statue, tree, building) 1-2 s (`max_len` 2.0), between shots where people move. |
| Valuable moment | Watch a long clip whole and take the seconds in which something happens; a clip of a static subject (a parked train front) is dropped entirely (C12). Action shots start at the action, not the preparation; a jump ends after the last landing. |
| Speech | A shot of someone speaking to camera waits until the sentence ends (cut 0.3-0.5 s after the last syllable); music ducks 8-10 dB only under the speech, starting 0.4 s before the first word and recovering within 0.8 s after (C10). |
| Fast camera motion | Whips, jerks and shakes never go into the film; trim the stop-recording double shake from every tail (C08). |
| Fast-cut bursts in shorts | 3-5 shots per burst, each at least half a beat, at most 3 bursts, 8-12 s between bursts; fast track for fast shorts (C14). |
| Sound at the end | Music fades to 0 and the film keeps 1 s of silence; do not hard-cut music (a hard stop is allowed only on request, with a 15-20 ms fade to avoid a click). |
| Picture rhythm | Fast; similar pictures flip quickly; use video clips, not only photos; group photos first. |
| 360 framing | A view of 90-110 deg looks natural, past 120 it starts to distort; two or three keyframes per shot, eased moves; with a walking or riding subject use the rule of thirds and leave space ahead. 8K at 90 deg leaves about 2.7K of detail, so export 1080p or 4K and never upscale digitally. |
| Hyperlapse | A normal 360 clip sped up to about 16x; time-lapse and trains can be split into segments with different speeds. |
| Cuts and music | Place cuts on the beat only where it matters (section seams, drops, the bass returning). Hold hard cuts to between the beat and 3 frames before it (0 to about -100 ms at 30 fps), never late. See `transitions.md` for the measured behaviour of professional cuts. |
