# Directing grammar: plan the shots, then set the keyframes

Nine sections (principles 1-6, then per-chapter looks, recursive endings and leftover points) for deciding **what each chapter shows and how the camera shows it**, before any click in Studio. Numbers were measured from a reference 3D presentation and from studio-produced anime action sequences (2026-11), then translated to travel footage. Numbers marked *starting point* are judgment calls for live-action: tune per edit. **Studio-specific behaviours marked untested here have not been tried on either Windows or macOS** (the basic Studio operations themselves were spot-tested on both; see SKILL.md Platform status).

Curve names (icons 1-6) are the ones in `camera_moves.md`: 1 linear, 2 fast-in slow-out, 3 slow-in fast-out, 4 fast-in fast-out, 5 slow-in slow-out, 6 None (hold).

## 1. Decide the quantity to show

Per chapter write down four things before editing (SKILL.md step 1b):

| Item | Rule |
|---|---|
| Quantity | One number or one feeling (altitude, queue length, how wide the cloud sea is). |
| Ruler | One real object the camera can see; a person's whole body, feet included, is the best. 2-3 levels of reference at most. |
| Reveal move | One camera move of 1.5-2.5 s that makes the quantity visible. In already-moving footage the captured displacement is the reveal; at night or on shaky footage, a change of light or a hard cut between two fixed angles. |
| Intensity knob | Which single knob this chapter opens: cut density or camera-move amplitude (principle 4). |

The number caption enters only **after** the reveal move has arrived. The move is there to show the quantity, not to decorate.

## 2. Direction is edited; displacement is captured

Studio changes only yaw, pitch, roll, FOV and projection. Any move that needs parallax (rising, pulling away, passing an object, orbiting, following) must be **shot** that way: `capture_checklist.md`.

- Sort footage before editing: **reframe-able** (static or slow camera) vs **already-moving** (the camera travelled). For already-moving clips lock the direction only; do not stack reframe moves on top.
- Scale changes (starting points from a 7-page follow-up analysis of the reference presentation, adversarially checked 2026-11):
  - Keep one **unchanging reference** across the change (same line, same lamp, same composition).
  - When the scale changes, let the old subject **shrink and stay in frame**; do not cut it away.
  - A reveal works three ways: a horizon line moving (water level, cloud-sea line), lighting (sunrise), or pulling out and re-framing **all** of it.

## 3. Beat structure

| Rule | Value |
|---|---|
| Each beat | delay, action, hold. Hold is about 40 % of the beat (measured 0.26-0.66, median 0.42). |
| Delay | Only on the first beat of a chapter. |
| Last beat of a chapter | Holds longest. |
| Escalation | Later shots in a chapter get faster, wider or more rolled; shot length x1.14-1.71 each (measured on four pages). Biggest shot goes last. |
| Cut point | The new shot is already moving on its first frame (59 % of anime cuts; "still to moving" is 1.8x as common as "moving to still"). |
| Easing | Asymmetric: one end fast, one slow (only 17 % of moves are slow at both ends). Symmetric (curve 5) is for the reveal shot and the closing shot only. |

Studio: use curve 2 into a hold and curve 3 out of it; curve 1 between mid-move keyframes. Curve 5 over a whole move makes every middle keyframe pause.

## 4. Cut to sections, not to every beat

- Titles, chapter joints and accent events line up with the music's structure; inside a section, cuts follow the action. A cut-on-onset rate must be compared with a random baseline (0.32 vs 0.30 measured), so do not claim beat-sync from it.
- **Two knobs per section**: cut density and move amplitude. Open one. Only the film's peak opens both, for 2-3 s.
- Narration and reveal take turns: no speech during the reveal move; speak 0.3-0.5 s after it lands (starting point).
- Alternate information and action sections every 6-12 s (starting point); info sections 2-5 dB quieter.

## 5. Use the last frame as the next frame's material

White into white, sky into sky, a filled frame as a clean base, an occluder hiding the cut. Special transitions only at chapter joints or event points; hard cuts at least 80 % (85 % in the anime sample). Details: `transitions.md`.

## 6. One rising curve for the whole film

- **Open**: ordinary (long-form 3-5 s, short <= 1.5 s), then one small anomaly inside the shot, then it bursts open.
- **Close**: return to the opening camera position and framing with one small change (roll 1 deg, picture about 3.5 % smaller). Shoot that opening position with the ending in mind.
- A recap runs **forward** only, 0.5-1 s per chapter, at most 12 s total. No reverse, no rewind.

## 7. Give each chapter its own look (one change of grade per beat)

The reference presentation never looks the same twice: every page has its own palette, texture and post-processing, and the change itself tells the story. Starting points, translated to travel footage:

- **One look per chapter, decided in the plan.** Pick a main time of day or weather per chapter (overcast, golden hour, night, dawn) and a flat-vs-cinematic texture. Shoot a second time of day at the same place when a chapter needs an inner turn.
- **Flat for "dull reality", cinematic for "the real thing".** The reference left boring or printed-paper pages ungraded (no tone mapping, no grain) and gave the climactic pages a film look (tone mapping, vignette about 0.1-0.35, grain about 0.016-0.035, a red-biased halation glow). Gradients inside a chapter follow the emotion: night to day lowers bloom and raises contrast.
- **At most one major colour-temperature turn per beat**, finished in 2-5 s and placed on the emotional turn (measured: about 3 s, 5 s, 2 s on three pages; one page deliberately locked to a single brown tone from indoors to space, to say "the same thing keeps going"). A turn every few seconds loses its meaning.
- **A quick burst of looks, then a brake.** The opening cycled about 11 styles at roughly 0.5 s each (about 6.5 s), then slowed to 4-5 s of soft gradient (about 4.5 s), flashed white for about 0.5 s and only then showed the subject. Suggested ratio fast : slow about 1.3 : 1; reveal through a flash to white, not a hard cut. Travel version: cut one busy 8-10 s fixed-camera clip into 0.5 s pieces and give each a different view preset (Tiny Planet, MEGA, ULTRA, LINEAR), a different yaw (60-120 deg apart) and a different filter, then slow down with a gentle push (FOV 100 to 80 over 1.2-2 s, curve 5) before the reveal.
- **Studio**: Color and filters apply to a whole clip and cannot be keyframed. For a turn inside a chapter, split at the turn, grade the two parts separately and dissolve 1-2 s over the joint; for a whole-chapter single tone apply one filter (a black-and-white or warm-brown one) to every clip of the chapter. Vignette is in Effects, grain is a film-noise effect; bloom and halation have no equivalent (nearest: Light > glow or soft-light). Smooth in-chapter fades: ffmpeg `colorbalance`/`curves` with time expressions, or `sendcmd`.
- Keep the look changes **tied to the story**, not decorative: a static vignette on its own was rejected outright by a reviewer ("I want dynamic transitions, not a vignette").

## 8. Recursive endings: the film folds into itself

The reference presentation ends three ways at once, and all three are about the work containing itself:

1. **The next one is inside this one.** One page was a stack of flat boards; each beat showed the next board small in the corner (framed by a selection box), then pushed into it until it filled the screen. The last beat did not stop: it kept drilling through layer after layer (about 3-4x scale per layer, each layer tilted 5-15 deg more, a different pattern on every layer), speeding up exponentially (about e^2.25x over 7.5 s) and then settling to a constant rate so it can run long without nausea. Two earlier beats teach the rule (one push = the next generation); only then does the last beat open up, so the acceleration reads as loss of control, not as a glitch.
2. **The whole work shrunk to a strip.** On the second-to-last page, every earlier page's last frame was stored as a small card and the cards were laid out along one curve; the camera first held 3 s, then slid down the strip (about 9 s, slowest at both ends, fastest in the middle), rested on the first, flat card, turned to the side to show the whole curve, and looked up at the same strip standing like a wall. Recap in a film: **forward only** (no rewind, see `house_rules.md` C01).
3. **Return to the opening, changed by one degree.** The last page repeated the dull opening template, held it, then tilted 1.0 deg and shrank about 3.5 % (a black margin appeared) and held 8 s.

Travel-film translation (the strip-of-thumbnails idea in step 2 plus step 3 is the "recursive ending"; suggested application, judgment):

- **Recap strip**: after the last chapter, 0.5-1 s of each chapter's closing frame, in order, 6-12 s total, durations short-long-short (for example 0.5, 0.4, 0.3, 0.25, 0.25, 0.3, 0.5 s), the last two or three at 2x with Motion Blur. If the finished film's chapter frames can be shown as small thumbnails (a row or a wall), keep that as a **post-production overlay** (HyperFrames or ffmpeg scale + overlay with logarithmic scaling per frame); Studio cannot place clips on a curve, cannot layer a clip as a thumbnail inside another and cannot reverse.
- **Nested frames in real footage**: find a chain of frames inside frames (window, doorway, arch, tunnel mouth, mirror, a phone screen playing the last scene, a picture frame). Per segment push FOV about 110 to 35 over 0.8-1.2 s (curve 3, slow start, fast end; **not** the "Slip-In" label, which is fast-in slow-out), aim yaw/pitch at the frame centre, and hard cut to the next segment's wide opening at the tightest frame; accumulate 5-8 deg of roll per layer. In the climax shorten every segment (2.0, 1.5, 1.1, 0.8, 0.6, 0.6 s), speed the last ones to 2x+ with Motion Blur. If you can physically walk through the doorway, do, and film the start inside with a composition similar to the frame content (real parallax).
- **Return to the opening position**: end on the same location, height and heading as the opening shot with a small roll keyframe (about 1 deg over 1-1.5 s, FOV 80 to about 83, curve 5); 86 shrinks about 7 %, which is too much. Roll rotates only the picture: titles or stickers on top do not tilt with it; rotate the whole frame in post if text must tilt too. The black margin of the original needs post (scale down + pad onto black).
- **A year in a box**: a unit that contains the whole previous scale (push into one grid cell and find a full calendar inside) works as the entrance to the next chapter without any transition; push FOV about 110 to 35 aimed at a door or window, split at the narrowest frame, and continue indoors from the same heading at FOV 35 pulling to 100 (curve 3). The card enters only after the push lands.
- **Parting ending (two riders splitting up)**: wide forward view while the other rider is still ahead, then a hard cut to a tight view (FOV about 30-40) on the gesture (a wave), then a cut to the reply detail (the dash high-beam indicator blinking, a hand on the horn), then back to the wide view for the split at the fork. Find the detail frame by frame on the original file, never by guessing. Put the last line in the empty sky, in the restrained film end-title manner (`typography.md`).

## 9. Other points from the reference that are easy to lose

- **Release beat** (an object pops up, the camera follows, the colour warms): peak at about 0.6-0.7 s, about one bounce and 1.2 s to settle; roll only one slow drift (0 to 1.5 deg over 3 s or more); warm the grade 2-3 s after the action settles; the caption enters last.
- **Title windows**: a caption enters near the end of the beat as the camera arrives (letter by letter or word by word, 0.8-2.4 s, median 1.6 s; 22 of 36 rose upward, 12 blurred in) and leaves in the first 0-1.1 s of the next beat (most often 0.8 s). Most pages were left-aligned with about a 6 % margin. Studio's Text has no rise animation; the closest are Text templates with per-letter animation (pick by the preview); letter-by-letter rise is a post job. Keep vertical-short text out of the top 14 % safe zone.
- **Scale ladder**: each beat names a bigger "everything" and frames all of it again; occluders hand over between rungs (a passer-by or a pillar moves away): only real shooting can do this, Studio only composes.
- **Scale relative to the camera**: keep the composition constant while the world grows (the same person standing in front of ever-larger things: bicycle, car, bus, building, mountain, each shot with the camera at the same relative position and height). Use the same pan/tilt/FOV for each segment (0.4-0.6 s each), then open the last segment's FOV from 80 to 120+ as the reveal. Studio cannot change the scale of one clip.
- **Corner counter**: a small monospace number in a corner (about 1-1.5 % of the frame height) that only grows through the film and resets at the end; in-shot counters update every 0.5 s with a 0.2-0.3 s roll. Studio's Text can only be edited per segment by hand; ffmpeg `drawtext` with `%{eif:...}` computes values from time (cumulative km, altitude, day number). A GPX log must be interpolated by your own script to feed it.
- **Water line**: a layered half-sea half-sky frame (lens centre 3-5 cm above and below the water surface; 15-20 cm lower is fully submerged) and a sunrise reveal (time-lapse from before dark to sunrise from a tripod, then at most 1-4x speed-up) are shooting jobs, not edit jobs.
- **Stepped 'repeated frames'**: the opening's selection box, cursor typing and a chart that bends upward are small-area changes that read as "still dull"; a frame-difference measure will under-count them. A rule of thumb for the quiet-sabotage phase of a film opening: about 10 s of small changes (a caption edited, a small shift), then the burst.
- **Cut to a unified world**: 12 of 12 page joins in the reference used a transition built from the previous frame's material; none was a plain hard cut. That is the presentation's identity, not a travel-film rule (hard cuts at least 80 %).
- **Time scale**: the reference pages ran 27-46 s each for a speaker; shorten for travel: transitions 0.3-1 s, moves 1-2.5 s; only a long-form climax uses close to the original lengths (1.9-3.4 s).
- **Long-form vs short**: long-form learns the presentation's continuous world (one camera path per chapter, almost no hard cuts); the vertical short learns from the anime (hard cuts first).
- **Selection box as a focus pointer**: an editor-style rectangle framing the subject appeared on about 9 of 13 pages and strings shots together in the montage (the box carries over from one shot to the next); accelerate the montage first, then slow it. Studio has no such overlay: it is a post overlay (HyperFrames); a tracker's boxes must be converted to the re-framed coordinates first.
- **Ten physical-metaphor transitions, each used once** (a flat page retreats into a board in the new world, paper folding into a boat, white card into white impact dust, a tear that becomes a split line, a line of light opening into the picture, a real wave washing over): the Studio-feasible part is material continuity and shape-aligned hard cuts (`transitions.md`); one metaphor per film keeps it special.
- **Simulated incoming-call opening** (a hook for a voice-led piece): a ringing and vibrating call screen, a finger tapping answer, an in-call state, then a push-in on the caller's avatar, before the first picture of the film. Draw a generic call interface of your own: no brand logos, no official ringtone, and a ringtone you synthesise yourself. Hold the ring long enough to read as a real call (a few seconds more than feels necessary), keep any music out until the call is answered, then fade it in, and cut or blur into the first scene with a soft transition. Lay the ringtone over the voice only after the voice loudness is set (see `audio_sfx_music.md`).
- **Axes arrive apart**: pan, tilt and FOV rarely land together (8-42 % of the move apart); an extra keyframe lets yaw arrive before pitch or FOV (`camera_moves.md`).
- **Not adopted**: rewind recap (forbidden by C01: use a forward montage); the "fisheye gradient" is a grid zoom, not a lens-projection change; the card that converted a horizontal FOV of 90 to a vertical one of 110-120 was withdrawn (check in Studio whether FOV is horizontal or vertical before giving numbers); a moving split line cannot be made with `crop` (its width is computed once) - use `maskedmerge` with a `geq` mask.

## Long-form vs vertical short (starting points, tune per edit)

| Item | Long-form 16:9 | Vertical short |
|---|---|---|
| Transition | 0.3-1 s (near 2-3 s only at the climax) | mostly hard cuts |
| Camera move | 1-2.5 s | 1-2.5 s |
| Hold | 0.7-1.7 s, about 40 % | about 20 % |
| Escalation | within each chapter | only "last shot biggest" |
| Shot length from 24 fps anime | x1.5-2 longer for live action | same |

Source: reference 3D presentation and anime action sequences, measured 2026-11; live-action conversion is judgment.
