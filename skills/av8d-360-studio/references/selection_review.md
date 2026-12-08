# Selection, frame sampling and acceptance review

Between the footage inventory and delivery: what has been looked at and how to prove the finished film is correct. The matching hard rules are in `house_rules.md` (numbers are given in each section); this file is the how.

## 1. Selection: watch whole segments first, then cut

1. **Label**: when there is a lot of footage, build contact sheets first (5 frames per file, 24 frames per day), then label each file with description, place, people (two-person group photo / single person / nobody), quality, whether it is a hero, highlight times, and, for 360 clips, which directions are worth looking at (front / back / left / right / up). Name thumbnails after the **original file names**, not list numbers (list numbers change when the list is reordered, and old thumbnails would be used by mistake).
2. **When there are hundreds of videos, run a highlight scan**: preprocessing (contact sheet, per-frame displacement, volume curve) -> batches -> one reading pass and one counter-check per batch -> one completeness review -> merge. Tag each segment with a role: `primary` (first cut priority), `backup` (repeat of the same scene), `drop` (overturned or scored 2 or below); a segment where the camera moves but the subject is still gets `use_as: detail_insert` and `max_len: 2.0`. After that, always read the merged file when picking shots and do not pick again from impressions. Turn the result into a list that reads well on a phone for the user.
3. **Watch the whole segment, not just the head**: for long clips, extract a frame every 1–2 seconds to look at the action (C12); the action descriptions in the labels must be checked against the original.
4. **Do not use a shot that captures only a still subject**; a subject that never moves can be used only as a 1–2 second detail insert (C12).
5. **Trim the lead-in off action shots**, and cut only after the action is finished (C12).
6. **Separate themes and no repeated footage**: each passage of a short has a different theme, and the same footage or the same passer-by does not repeat across two passages; exclude strangers' faces or close-ups, frames full of the back of a head, hands or objects sweeping across the lens, and whip-pan frames (C14).
7. **Speech list**: for every shot with a human voice, decide once whether the person is speaking to the camera (C10).

## 2. Frame sampling and the per-frame displacement threshold

- **Per-frame displacement**: compute each frame's picture displacement using the median of optical flow (Farneback) or adjacent-frame differences; **the starting spike threshold = max(5, 4 x median)** (unit: optical-flow pixels).
- **Keep in and out points about 0.3 seconds away from before and after a spike**, then extract frames to confirm (C08). Do this for both flat and 360 clips; for 360, compute on the panorama before framing and again after framing.
- **Look at the end and the head of every shot**: the camera's stop-recording gesture (a quick double wave) lands at the end.
- The displacement series can also be used to find passages where "the subject moves while the camera is steady" (subject moving, small background displacement).

## 3. Checks for 360 framing

- **Full body**: before setting keyframes, extract one frame and confirm that the person's whole body and feet are visible; if the person is at the bottom edge, lower the pitch or widen the view (C11).
- **Edges**: after framing is settled, extract a few frames from the head, middle and tail; if the person's hair or body touches the edge or leaves the frame, adjust yaw or widen the view and re-export; if sleeves, shoulders or a bag come into view, change direction or cut those frames, and if that cannot be avoided, drop the whole shot (C04). For the person holding the camera, only a complete head is required.
- **Duration**: 4–6 seconds for a shot with no action or speech; a 360 look-around should not exceed about 8 seconds.
- **Image detail limit**: the framing quality limit is about "field of view x panorama width / 360" pixels; framing 8K at 90 degrees leaves about 2.7K of detail, so outputting 1080p or 4K are both fine, but do not upscale digitally any further.
- **Keep the framing parameters**: save yaw / pitch / fov for every shot so they can be matched back when upscaling or re-exporting later.

## 4. Scan all directions when finding keyframes in 360

Per C19: first set the time window from the user's clues about place and event; at each stop, make a 6-direction (every 60 degrees) look-around contact sheet, plus enlarged frames every 0.25 seconds across the rear +-30 degrees; attach confirmation images to the candidates so the user can identify them. For eating actions, catch the moment the food goes into the mouth, include every instance, frame close enough that the food is recognizable, and confirm with 5 fps frame extraction before handing over the film.

## 5. Blacklist

When footage is rejected, immediately open a "permanent blacklist" section and add an assert to the build (C16). Write the blacklist into the spec of a new version and run the assert before building. Only the user can lift a ban, and only explicitly.

## 6. Use stabilized footage for the review version first

The 360 review version shown to the user must first get the official FlowState stabilized panorama (C07). The LRV is used only for internal judgment. The standard deviation of per-frame displacement can be used to quantify "how much more the preview shakes than the stabilized version".

## 7. Quick preview before heavy work

Procedure (C25): run the full chain on the `--quick` path -> extract frames and tile a comparison sheet (the midpoint of each segment plus each join at offset +-0.4 seconds) -> check composition, window position and caption color legibility -> only then run heavy work such as upscaling and frame interpolation. If the specs change, throw it away and rerun. **Use a contrasting color (red) for the gaps in the tiled sheet, not gray**: gray gaps would hide any gray border the video already has.

## 8. Frame-extraction acceptance around joins

- **Every xfade or transition join**: extract one frame each at offset -0.4 / +0.4 seconds and tile them into a comparison sheet. Look for ghosting (the crop windows of the two segments do not match), jarring position jumps, and captions being cut off (C06).
- **Every shot boundary**: check captions and audio against 1 second before and after (C20). A shift of a whole track can be seen only at the boundary frames.
- **Burst passages in shorts**: each shot has only 7–8 frames, so pull out each shot individually and look at it, rather than relying on evenly spaced extraction across the whole film (C14).
- **Web recording footage**: verify full-frame fill first. For example, Playwright's `recordVideo` outputs 1080x1920, but the web page may actually be drawn only in the upper-left about 815x1449 with gray (RGB 128) filling around it; cutting that straight into a finished film gets rejected as "the picture is off and does not fill the frame". Fix: for each segment, first apply `crop=815:1449:0:0,scale=1080:1920:flags=lanczos` and then the other filters; when changing the viewport or deviceScaleFactor, first extract one frame and use PIL to search inward from the bottom-right corner for the boundary that differs from the gray background, to work out the actual content box; only `isMobile:true` hides the desktop scrollbar; extracting a single frame from webm with `-ss` is unreliable in time, so to hit a time point use `trim=start:end,setpts=PTS-STARTPTS,fps=4,tile` to extract consecutive frames; to record a drag, use `mouse.down` -> `mouse.move` in segments -> `mouse.up`, filling in all the points of the drag.

## 9. Locating a time point in the finished film

When the user reports "MM:SS" (C18): first extract 5–8 frames within +-3 seconds of that second in the finished film to see which shot it is; then go back and find the clip; after fixing, extract frames at the same time point again and compare. Any time point reported to the user is always recomputed from the finished film's edit table and checked by frame extraction; after a global shift of the whole film, recompute every hard-coded time.

## 10. Content-structure gate

See C20. Specifically:

| Deliverable | Numeric check (minimum) | Content check (required) |
|---|---|---|
| Audio | Duration, peak, LUFS | Look at the `showspectrumpic` spectrogram with your eyes: harmonic horizontal stripes, discrete notes, transient columns; compare windowed `astats` RMS with the design intent |
| Video | Resolution, frame count, CFR, audio-video sync | Visual check by frame extraction: overlaid text, layout, safe area, caption legibility; 1 second before and after each shot boundary |
| Speech passages | Loudness difference | Measure "original sound minus music" on separated tracks; check whether the range was covered wrongly |
| Overall | Loudness and true peak (C23) | Watch the finished film through once in full, especially the frames with the most text and the ending |

When dispatching work, write the content thresholds into the acceptance criteria; before handing over, generate the images yourself independently from the finished file. After completion, ask about leftover intermediate files (C21).

## 11. How to measure whether cuts land on the beat (needed only when quantifying beat alignment)

- **Do not trust the tempo from `librosa.beat.beat_track`**: it will pick up a 170 / 85 BPM song as 112 BPM, and comparing cut points would give a false "completely off the beat".
- **Beat grid**: first separate `percussive`, take the onset peaks, and for 60–200 BPM (step 0.02) compute the phase-locking strength |mean(exp(2πi·t·bpm/60))|; take the maximum as the fixed beat grid, with the phase set to the mean angle; above 140 BPM treat it as the eighth-note layer, with the beat = half; only when the locking strength is below 0.08 (variable-tempo songs, orchestral) fall back to librosa's dynamic beats and mark them unreliable.
- **Test**: do not compute only "the share of cut points within +-50 ms of a beat" — a fixed lead (editors often cut 1–4 frames early) makes it look like chance. Add a **phase-independent test**: compute R of the cut times against the beat period and compare it with the 95th percentile of the same number of random times; if it passes the threshold, look at the mean phase to get the lead.
- **Multiple comparisons**: testing both the beat and eighth-note layers for each film means that among 45 films, 4–5 will pass by luck alone, so discount the conclusion.
- **Use the actual fps for video time** (`ffprobe r_frame_rate`); a 720p file downloaded from the web may also be 60 or 59.94 fps.
- For the use of the conclusion, see the section "Cuts and music" in `transitions.md`.
