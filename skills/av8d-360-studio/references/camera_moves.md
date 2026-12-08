# Camera-move recipes: cinematic vocabulary -> Insta360 Studio keyframes

Goal: borrow the camera-move vocabulary and pacing of AI-video tools (Higgsfield's camera-control presets are used here as the reference list) and reproduce what is physically possible by **reframing 360 footage in Insta360 Studio**. Nothing in this file calls a generative model.

Reframing changes only the virtual camera's **direction (pan/yaw, tilt/pitch, roll), field of view (FOV), distance and projection**. It cannot move the camera through space, so moves that need parallax are out of reach.

Legend: **Yes** = fully achievable; **Approx** = close approximation; **No** = needs a real camera move or a generative model; **Capture-dependent** = only if the footage was shot that way.

Move meanings follow the public descriptions on Higgsfield's camera-control pages (higgsfield.ai/camera-controls, read 2026-11-09); the Studio recipes are this project's own.

## Studio building blocks

| Block | Where | Notes |
|---|---|---|
| Keyframe on Pan / Tilt / Roll / FOV / Distance | Clip detail -> reframe (viewfinder) | Right-click the preview or use the keyframe button. Copy / paste / delete keyframes supported. Needs an **original** 360 recording (insv) or 360 photo (insp; spot-tested: keyframes work on an insp, only Deep Track is missing there) and, in project editing mode, a project ratio other than 2:1. Keyframes are ignored by a 360 (equirectangular) export. Set the first keyframe with the diamond beside the View heading; for the next value, move the playhead, **double-click** the pan/roll/tilt field, replace the number and press **Enter** - a second keyframe is created automatically. Very long keyframed projects may drop late keyframes: keep heavily keyframed sections under ~10 min per project. |
| Keyframe transition curve | Between two keyframes | 6 icons, **no tooltips**. Measured by sampling pan between two keyframes (Studio 6.0.8), in icon order: 1 linear (default; string name Smooth Dissolve), 2 fast-in slow-out (Slip-In Fade-Out), 3 slow-in fast-out (Fade-In Slip-Out), 4 fast-in fast-out (Slip-In Slip-Out), 5 slow-in slow-out (Fade-In Fade-Out), 6 None = hold: the value stays at the earlier keyframe and jumps at the next one (export-checked on the Mac: no movement for a whole second, then the full change in a single frame, landing 1-2 frames after the keyframe). The playhead must sit **between** the two keyframes for the icons to be enabled. "None" is the nearest thing to a hard cut of the view; to cut the picture, split the clip. |
| View presets | Reframe panel, "Field of view" icons | On a 360 video clip (project editing mode, Studio 6.0.8) there are **5** icons: Tiny Planet first, then buttons labelled MEGA, ULTRA, DEWARP, LINEAR; an insp photo has 4 (no LINEAR). Spot-tested: **no Crystal Ball button** (the string exists in Studio's files; media editing mode was not re-checked). Defaults: 360 video FOV 80 / distortion 0.95, insp FOV 88. Tiny Planet sets FOV 155 and distortion 1.00 but does **not** change the tilt (it stays 0): set tilt yourself - +90 gives a tunnel-like look, -90 a different downward look. A crystal-ball-like look is therefore approximated with Tiny Planet plus tilt/FOV (inferred, not a named preset). |
| Speed / TimeShift | Speed editor | Per-segment constant speed (1 decimal). No Bezier ramps: build ramps from several segments. Spot-tested menu (lightning icon on the timeline toolbar): slow 0.125x / 0.25x / 0.5x, fast 2x / 4x / 6x / 8x / 16x / 32x / 64x, normal, custom speed, interpolation mode (Normal / Optical Flow). For a segmented ramp, split first (Ctrl+B cuts at the mouse position, see `operation_playbook.md`), then set each part. Dragging the end brackets of the speed bar lengthens or shortens the clip and changes its speed (e.g. 0.9x); it does not select a sub-range. |
| Motion Blur | Speed editor | Only takes effect at **>= 2x** and only in the exported file. Spot-tested: setting 2x switches Motion ND on by itself (range 85, strength 50; "Imaging" tab); an exported 2x clip had clearly more edge blur than the same source at 1x. |
| Frame Interpolation (optical flow) | Speed editor | Only for slow motion, only visible after export. Spot-tested at 0.5x: the export had interpolated in-between frames (1 near-duplicate frame in 90), the 1.0x control showed larger frame-to-frame change. |
| Deep Track | Clip detail | Follows a person/vehicle/animal. **Cannot coexist with keyframes in the same span** and cannot sit inside a transition. Split first. Spot-tested on an X6 8K 360 clip: the app lets you click an auto-detected target (green box) or draw one, then tracks to the end of the clip by itself (a 12 s clip took about 18 s) and the view turns toward the target. Checked on the Mac (Studio 6.0.8): a 5 s clip finished in under 5 s, and in the export a drag-selected group of distant walkers had its horizontal position at about 45-52 % of the frame width in ten frames sampled across the clip. The view turned only a few degrees and the target sat near the direction of travel, so tracking through a large turn is still untested. If the clip carries in-camera reframe data, the Deep Track button is missing until you press Delete View Data. |
| FlowState + Direction Lock + Horizon Lock | Clip settings | Turn on for anything handheld or on a vehicle before reframing. Direction Lock follows the vehicle heading through turns. |
| Camera-movement templates ("Movement", Studio >= 5.8.8) | Movement library in project editing mode | Studio 6.0.8 shows 7 groups (Popular 5, In 8, Look Around 3, Tiny Planet 3, Classic 6, Highlights 6, Advanced 2; 31 unique items, e.g. Forward Orbit, Tiny Planet Flip, Slow Push-in); the string files also name Forward and Festivals groups that this build did not show. 360 clips only; project ratio must not be 2:1; a template **cannot share a clip with Deep Track or keyframes** (split first); needs >0.5 s span; downloaded on demand; "+" applies it to the clip under the playhead. Spot-tested (Forward Orbit): it rewrites the view keyframes (pan 180, FOV 128.7, distortion 0.50) and adds Delete Camera Movement. **Refused** ("cannot add camera movement here") on flat clips and on 360 clips that carry in-camera reframe data (X6 clip with a Delete View Data button): press Delete View Data first, then it applies. |

## Move table

| Move (reference name) | 360 reframe | Studio recipe |
|---|---|---|
| Crash Zoom In / Out, Rapid Zoom | Yes | Two FOV keyframes 0.2-0.3 s apart (e.g. 110 -> 45), curve Slip-In Slip-Out. Add a whoosh in post (Studio has one audio track; see `audio_sfx_music.md`). |
| Whip Pan | Yes | Yaw keyframes ~0.25 s apart turning 90-180 deg, curve Slip-In Slip-Out. For real blur, set that short segment to >= 2x and enable Motion Blur. Cut (split) at the blurriest frame into the next clip. |
| YoYo Zoom (rapid in, snap back) | Yes | Three FOV keyframes wide -> tight -> wide, 0.2-0.3 s apart, Slip-In Slip-Out. Energy, tension or comedy. |
| Eating Zoom (dramatic push on a bite) | Yes | Aim at the person eating; FOV ~110 -> ~50 in 0.4-0.8 s, Slip-In Fade-Out; hold the tight frame through the bite. Caption at the tightest frame. |
| Push In / Pull Out (slow) | Yes | FOV change over ~1.2 s (push) or ~0.6-0.8 s (pull), Fade-In Fade-Out. |
| Pan / Tilt | Yes | Yaw / pitch keyframes; slow pans 6-30 deg/s read as calm, >150 deg/s reads as a whip. |
| Pan Reveal | Yes | Start on a near object, pan ~90 deg over ~1.8 s to reveal the scene. |
| Dutch Angle | Yes | Roll 10-20 deg, hold. |
| Fisheye | Yes | A wide view preset (the ULTRA / MEGA buttons) or a high FOV with distortion near 1.0; Tiny Planet plus tilt for an extreme look. |
| Hyperlapse / Timelapse | Yes | Speed 4-16x on a stabilized moving shot + Motion Blur. |
| Low Shutter | Yes | Motion Blur (>= 2x only) or Motion ND. |
| Speed Ramp | Yes | Split the clip into 3-5 segments: e.g. 1x -> 4x -> 1x or 1x -> 0.5x. Segments are constant-speed; keep ramp segments short (0.3-0.6 s). |
| Snorricam (rig on the subject) | Yes | Keep the view locked on the subject who carries the camera; background flows naturally. |
| Car Grip / Car Chasing | Yes | Third-person chase view from behind/above the rider or vehicle, FOV 100-110 or Ultra Wide+, Direction Lock on. Avoid reframing every few seconds. |
| Road Rush (speed blur, forward momentum) | Yes | Forward-facing view on a moving vehicle, that segment at >= 2x with Motion Blur so the roadside streaks; add a whoosh in post. |
| Match Cut | Yes | Editorial: hard-cut two frames with matching composition or motion (two red lights, two turns). |
| Aerial Pullback | Approx | Keyframe from normal view to Tiny Planet (tilt adjusted for the look you want); reads as "rising up" but it is a projection change. Same mid-move tilt caution as Tiny Planet in / out below. |
| Tiny Planet in / out | Yes | Keyframe 1 = Tiny Planet (set the tilt yourself; it is not chosen automatically), keyframe 2 at 1.5-2 s = normal view, Fade-In Fade-Out (or a Tiny Planet camera-movement template). Mirror at the end to bookend. **Check the middle of the move**: observed once with tilt -90 -> -10 over 2 s, the panel read about -99 at the midpoint and the export looked straight down at the hand holding the pole (cause not investigated). Avoid exactly +-90 (try -89) or add a middle keyframe (then use curve 3 into it and curve 2 out of it, so the move does not pause there), then run `qa_sheet.py` on two or three frames inside the move. |
| 360 Orbit / Arc / Lazy Susan | Approx | Camera position cannot change, so this is an in-place look-around: 3-4 yaw keyframes covering 360 deg over ~3 s (1.5-2x optional), or the "Look Around" template. Do not combine with Deep Track. |
| Head Tracking (look back at a passer-by) | Approx | Split out 2-3 s and use Deep Track on the person: the view turns as you pass. No keyframes in that span. |
| FPV Drone | Approx | Chase view + Ultra Wide+ + roll keyframes into turns + 2-4x with Motion Blur. No real fly-through path. |
| Bullet Time | Approx / No | True bullet time needs the camera's Bullet Time capture mode. From normal footage: slow motion (optical flow) + fast look-around. |
| Wiggle (slight shake + smooth reveal) | Approx | Studio has no shake effect: 3-5 tiny roll/yaw keyframes (about +-2-3 deg, 0.1-0.15 s apart) at the start of one smooth FOV or yaw reveal. Do not turn off FlowState to get shake. |
| Hero Cam (fast orbit around the subject) | Approx / No | A true orbit needs the camera to travel around the subject. In place you only get a fast yaw spin past the subject (0.5-1 s, Slip-In Slip-Out); say so if the user expects a real orbit. |
| Buckle Up (low angle from beneath, as through a glass floor) | Capture-dependent | Only if the 360 camera was physically below the subject (low mount, floor level): pitch up 60-90 deg, FOV wide. Cannot be faked from eye-level footage. |
| Dolly Zoom | No | Needs parallax. FOV + Distance gives only a distortion feel. |
| Through Object, Super Dolly, Flying Cam Transition, Crane, Jib, Double Dolly | No | Need a moving camera. Out of scope for this skill. |

New recipes from the directing grammar (`directing_grammar.md`); measured on a reference 3D presentation and studio-produced anime sequences, 2026-11. **All rows below: untested in Studio on both Windows and macOS (recipe level).** Numbers are starting points.

| Move | 360 reframe | Studio recipe |
|---|---|---|
| Look-up to look-down sweep | Yes (rise feel: capture-dependent) | Two variants, 3-4 s, FOV widening to ~76, then hold. **(a) Front sweep** (what the reference measured, ~119 deg): yaw fixed, pitch +67 -> -52 through the horizon; with two keyframes use curve 5 (it is a reveal move); if you add a middle keyframe near 0, use curve 3 then curve 2 so the view does not pause there. **(b) Over the top cannot be done with Studio keyframes.** Tested on the Mac (A yaw 120 pitch +67 -> B yaw 120 pitch +88 -> C yaw 300 pitch -52, curve 3 into B, curve 2 out of B): Studio interpolates each number on its own, so B -> C swings down through the horizon (pitch was -35 partway) while the yaw turns 180 deg. The picture never crossed the zenith and never flipped left-right; it stayed upright. Pitch cannot go past 90. For a real over-the-top move, reframe the 2:1 export locally (ffmpeg `v360` with a rotation path) or use variant (a). Tall buildings, gates, trees, waterfalls; at most once per chapter. The feeling of rising comes from capture (`capture_checklist.md`). |
| Ground-level camera | Capture only | Shoot with the camera on the ground (three set-ups in `capture_checklist.md`); in Studio only set the view (pitch -10 to -25, FOV 110-120 for footsteps). |
| Stepped shake (hold-and-jump) | Approx | Curve 6 (None) holds the value until the next keyframe, so keyframes every ~0.1 s (3 frames at 30 fps) give stepped jumps: 8 jumps of 8-14 % of the view height, then 1-2 %, about 1.8 s, then a hard cut. Curve 6 gives clean steps (export-checked: a hold, then a one-frame jump at each keyframe); the keyframe count is still large, about 10 per second of shake. |
| Log push / pull | Approx | Move FOV so that tan(FOV/2) changes by an equal ratio per step and slows near the target: 3-4 FOV keyframes, each segment longer than the last, the final segment on curve 2 (fast-in slow-out), rather than one linear segment. Studio FOV spans only ~4x, so this is a speed feel, not a scale flight. Reveal shots, a push to a sign or subject. |
| Snap close-up after a big action | Yes | Right after a jump, wave or firework: 5-8 frames (0.2-0.33 s) of the face with a quick push, FOV not tighter than 45-50 on X6 8K. Stand-off scenes: slow over-the-shoulder pan plus a slow push or pull on the face. |
| Roll with meaning | Yes | Roll follows the direction of the action (a turn, a swing); a fixed tilt (Dutch angle) marks chaos or tension; shots where someone speaks stay level. |
| One becomes a crowd (pull-out) | Approx | FOV 45-50 locked on one person -> widen to show the whole existing crowd -> Tiny Planet closes the circle. Longer duration than a normal pull-out. No duplication feel and no real rise; queues, festivals, stations. |

## Placement rules that keep it looking human

- Use a move only where the content earns it; 1-2 uses of each signature move per minute is plenty.
- Fast moves (whip, spin, crash zoom) belong **on cut points**; in-shot moves are slow and cover half to all of the shot.
- A typical pleasing 360 reframe for travel/vlog: FOV 100-135, pitch -12 to -23 deg (slightly down), roll 0. In a 9:16 frame from hand-held pole footage, a downward pitch puts the hand at the bottom edge (observed at tilt -10, FOV 80): tilt up a little for vertical cuts.
- Reveal moves (turning the head to show something) only on stable shots; on shaky or night shots, cut between two fixed angles on the beat instead.
- Over-reframing makes viewers notice the 360 camera; keep a main angle and deviate for a reason.

## Asymmetric easing and cutting in motion

Measured on anime sequences (2026-11), starting points for travel footage; untested in Studio on both Windows and macOS (recipe level).

- Most moves are fast at one end and slow at the other; only 17 % are slow at both. Into a hold use curve 2, out of a hold curve 3, between mid-move keyframes curve 1. Curve 5 (slow-in slow-out) is for the reveal shot and the closing shot only; over a whole move it stalls at every middle keyframe.
- A cut should land **in motion**: the new shot is already moving on its first frame (59 % of measured cuts; still-to-moving is 1.8x as common as moving-to-still). In Studio, split the clip in the middle of a keyframe span, or start the clip on a curve 2 segment (fast at its start). Checked on the Mac: after a split in the middle of a linear pan, the second half kept the same values and rate (89.4 deg at the cut, 93.2 deg 0.1 s later, as interpolated before the split), so it enters moving. The export still holds for one frame at the split (a missing frame and a 66.7 ms timestamp gap; `operation_playbook.md` section 7, "One-frame hold at joints").
- Multi-axis moves rarely land together: the axes arrive 8-42 % of the move apart. Approximate with an extra keyframe so yaw reaches its target before pitch or FOV (inferred, untested).
- Speed ramp or whip: after the whip lands, decelerate and settle (curve 2 on the landing segment).

## Rules from reviewed edits

- **Intentional whip is not accidental shake.** A whip pan built from keyframes (above) is a designed move on a cut point. A real fast jerk in the footage, and the camera's stop-recording gesture (some cameras: two quick shakes at the end of every clip), never go into the film (`house_rules.md` C08). Find them by per-frame displacement, not by looking at thumbnails.
- **Framing people.** Keep the whole person including feet in the view; with a person at the bottom edge lower the pitch or widen the FOV (C11). Check the head, middle and tail frames for hair, shoulders or sleeves touching the frame edge. The camera holder needs only the head complete (C04).
- **Comfortable view.** A 90-110 deg view looks natural; past 120 deg distortion begins. 8K at 90 deg leaves about 2.7K of detail: export 1080p or 4K, never upscale digitally. Two or three keyframes per shot with eased moves; for a walker or rider use the rule of thirds and leave room in front.
- **Planet and 360-flip transitions**: at most 3-4 per film in total, more makes viewers dizzy (C15).
- **Food close-up (Eating Zoom)**: aim so the food is recognisable on the tightest frame. In one review FOV 45 was rejected as too far; FOV 30 with 0.5x slow motion was accepted. Capture the moment the food enters the mouth, every time it happens (C19).
- **No-parallax honesty.** Per-segment yaw/pitch/FOV and sticking the same person at the same template position across two clips (same-position relay) are re-framing jobs; real parallax stays a capture job (`capture_checklist.md`).
- **Save the re-frame parameters** (yaw, pitch, fov, time) for every clip you export, so a later re-render or super-resolution pass matches.
