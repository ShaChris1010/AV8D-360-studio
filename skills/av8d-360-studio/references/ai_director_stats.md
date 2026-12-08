# Insta360 AI director editing grammar statistics (black-box measurement, de-identified narrative version)

> This file records conclusions from black-box measurement of finished videos exported by the Insta360 app's "AI director": shot length, relation to the music, the kinds and frequencies of transitions and in-shot camera moves, and decoding results for camera-side analysis files and the insv trailer.
> Method: observe only the user's own files; do not decompile or instrument any Insta360 program.
> Samples: two AI-director outputs exported from the app. **Sample A**: 18.7 s, 9 shots; **Sample B**: 128.8 s, 54 shots (56 shots after the tool was revised). Whether the user corrected either of them is unknown, so they serve only as samples of kinds and rhythm. Sample codes, file names and machine paths have been removed; the original text and the full evidence table are kept in the maintainer's private notes (not included).
> Markers: **observation** = measured directly, with numbers; **inference** = derived from observations, not yet independently verified; **unknown** = cannot be measured, or measured but insufficient for a conclusion.
> For use only as a "pacing target" during development, not as preference (framing and selection preferences follow the user's labels). For uses see SEL-23, SEL-24, BEAT-06, QA-14 and QA-15 in `techniques_catalog.md`.

## 1. Pacing

| # | Rule | Marker |
|---|---|---|
| R1 | Shot length clusters at 1.8-1.9 s. Sample A median 1.87 s (9 shots, 8 fall within 1.7-2.1 s, the other one at 3.43 s is the opening template segment); Sample B median 1.90 s (54 shots, 38 fall within 1.7-2.1 s, p10 1.81 s, p90 3.77 s). The conclusion is unchanged after excluding shots whose source match score is <60 (A n=8 median 1.87 s; B n=34 median 1.90 s, p90 3.97 s) | observation |
| R2 | One shot is about one bar. Music tempo is about 128.0-128.2 BPM (one bar about 1.872-1.875 s), median shot length = 1.00-1.01 bars (about 4.0-4.1 beats). Of B's 52 shots without head and tail, 40 round to 4 beats; the mean distance from a whole beat is 0.145 beats (uniform random expectation 0.25), and the share falling within +/-0.15 beats of a whole beat is 65% (expectation 30%) | observation |
| R3 | Long shots are multi-bar: B has 5 shots at 3.6-4.0 s (about 2 bars) and 3 shots >4.0 s (including one of 9.93 s, about 5.3 bars). Clear clustering was measured only at the 4-beat level | inference |
| R4 | Cut intervals have a nearly fixed period: B's cut-period scan gives a best period of 1.905 s (R=0.71, random-shuffle p=0.058, **did not pass 0.05**), about 1.6% longer than the music's bar (1.875 s) | inference (downgraded after p value recalculation) |
| R5 | Whether cuts align to the music's beat points: only 9.4% of B's cuts fall within +/-50 ms of a beat (random-shift expectation 21.2%, p=0.94), and 18.9% within +/-100 ms of a bar line (expectation 10.5%, p=0.17); A is 75% within +/-100 ms of a bar line (p=0.02), but it has only 8 cuts with almost equal intervals, so it has no discriminating power. Conclusion: that length is about one bar is certain; whether the phase locks to beats or bar lines cannot be concluded from this data | unknown |
| R6 | The music is a template track, not live sound: both tracks have the same tempo (128.0 and 128.2 BPM); the median correlation between the output audio's loudness envelope and the source panorama audio is 0.37 (B) and 0.44 (A), no different from the baseline for "mismatched shots" (0.37, 0.42), so no live sound was detected; the median volume step across cuts is 1.3 dB (B) / 2.7 dB (A) | observation (no live sound) / inference (template track) |
| R7 | Chronological order: all 7 reliable shot pairs in A are forward; in B, 3 of 32 reliable pairs are reversed (9%, one adjacent pair going back 191 s). Neither has an "opening hook" (the first reliable shot is the earliest footage in both) | observation (2 samples) |
| R8 | Selection versus on-card analysis segments: the mean share of reliable shots whose source seconds fall inside the on-card `segments` (suspected highlight candidate segments) is 0.71 (A, 8 shots) and 0.67 (B, 33 shots); the baseline share of any time within the same file falling inside an analysis segment is 0.57 and 0.62. Only 6-14 percentage points higher, not enough to say the AI director selects by this table | unknown |

Other known characteristics (see FM-A23, FM-B24 and FM-B25 in `failure_modes.md`): the AI director does not deduplicate, may choose the wrong subject or dull frames, mislocates speech passages, and runs uniformly fast; the output music is a template track that may contain copyrighted pop songs and must not be carried straight into your own video; the output is 3840x2160 HEVC; the app-side AI director analyzes on the camera body while it is powered off and charging (last 30 days, non-i-Log), the output does not go to the cloud, and desktop Studio has no AI director.

## 2. Transition list (measurement tool `aidir_moves.py` 1.1; per-minute count = count / video minutes, A 0.311 min, B 2.146 min)

Criteria (revision 2):

- **spin**: near the cut at least 3 frames with |roll angular velocity| >= 60 deg/s, a consistent direction (frames in the opposite direction not more than half of the main direction), and an accumulated roll change of at least 30 degrees.
- **whip**: pan speed >= 200 deg/s, or >= 120 deg/s with a dip in sharpness.
- **blur**: Laplacian variance on both sides of the cut drops below 50% of baseline (or either side <20%) with no high-speed motion; or the sharpness minimum inside the dissolve candidate window is <35% of baseline.
- **dissolve**: must have blend evidence: the fit residual of alphaA+(1-alpha)B against the middle frame is <= 50% of the residual of A alone or B alone, and sharpness has no large dip (>=35%).
- **graphic_wipe**: a dark (luminance <70) large flat region (>=80% of 10x10 blocks with standard deviation <3) for >=3 consecutive frames, with the window extended until the flat share is <30%; a template graphic (black-background torn-paper reveal and similar).
- **light_leak**: a sudden brightness rise plus a warm shift, or a flash of extremely high brightness (>=235).
- **zoom**: zoom speed >= 1.2 powers per second, and only with radial blur (sharpness dip <35%, zoom speed >=2) is it given high; speed without blur -> unknown.
- **hard_cut**: continuity break (correlation <0.35 and difference >20 -> high; <0.6 and >12 -> medium); no break and no other feature -> unknown.

| Kind | Sample A | Sample B | Length | Marker |
|---|---|---|---|---|
| hard cut hard_cut | 1 (3.2 / min) | 45 (21.0 / min, 83% of transitions) | 0 | observation |
| whip whip | 3 (9.6 / min; 2 high, 1 medium) | 1 (0.5 / min, 0.20 s) | A median 0.17 s | observation |
| rotation spin | 4 (12.9 / min, all high) | 0 | A median 0.38 s (0.23-0.43) | observation |
| blur blur | 0 | 2 (0.9 / min, high) | 0.27 s | observation |
| light leak / white flash light_leak | 0 | 2 (0.9 / min, high) | 0.33, 0.37 s | observation |
| zoom transition zoom (radial blur) | 0 | 2 (0.9 / min, high) | 0.10-0.20 s | observation |
| template graphic graphic_wipe | 0 | 1 (opening 0-0.43 s, medium) | 0.43 s | observation (whether every video has one is unknown) |
| dissolve dissolve | 0 | 0 | - | unknown: the 2 judged as dissolve before the revision both failed the blend-evidence test (severe sharpness dip, reclassified as blur); not measuring any in the outputs does not mean the AI director has none |
| undetermined unknown | 0 | 1 (low: fast zoom speed but no radial blur) | 0.13 s | unknown |
| little planet / tunnel in-out | 0 | 0 | - | unknown: the tool can detect it (negative control passed), but none was measured in the outputs; Sample A has a little-planet-like picture at about 11 s that was missed because source feature matching was insufficient (<30 inliers) |

- Sample A's transitions are mainly rotations and whips (7 of 8 transitions), and Sample B's are mainly hard cuts (45 of 54). The difference is large; it may be a difference of day, or because A is only 18.7 s long and the template schedules transition effects more densely (observation; two samples are not enough to tell the cause).
- A's 9.40 s transition (checked against frame grabs): in the previous shot a hand or body blocks the lens, and on cutting to the new shot the picture is tilted about 90 degrees and rights itself within 0.1-0.2 s; judged as spin (9 frames of same-direction roll, accumulated 97 degrees).
- Two misjudged before the revision: B's "dissolve" at 40.63-40.90 s is actually a blur transition (both the outgoing and incoming pictures are out of focus, with no double exposure), now judged blur; B's "spin" at 0.23-0.47 s is actually the opening black-background torn-paper reveal plus a sticker title card, now judged graphic_wipe (0-0.43 s). Also, B at 36.5-36.9 s is a white flash (checked against frame grabs), now judged light_leak.
- From tool version 1.2, `find_spike_cuts` (an isolated huge single-frame difference: diff>25, corr<0.7, diff more than 4 times the maximum of the neighboring frames) and `find_dips` (luminance <15 with a local background >35, window <=1.5 s) were added, along with a new transition type `fade_black`, restoring missed cuts for "hard cuts with similar appearance on both sides" and "fade-to-black transitions"; as a result B went from 54 to 56 shots (two new cut points), and the transition counts were updated to hard_cut 46, blur 2, light_leak 2, zoom 2, whip 1, graphic_wipe 1, unknown 2; the median shot length is still 1.90 s; the unknown ratio is 2/76.

## 3. In-shot camera move list

| Kind | Sample A | Sample B | Median length | Shots where it often appears | Marker |
|---|---|---|---|---|---|
| push_in | 0 | 7 (3.3 / min) | 1.17 s (0.63-1.7) | median shot length 2.1 s, the move covering about 34-91% of the shot | observation |
| pan_slow slow pan (6-30 deg/s) | 2 (6.4 / min) | 5 (2.3 / min) | 1.03-1.15 s | pitch near horizontal (median -9 to -24 deg) | observation |
| pan_reveal pan revealing a new scene | 0 | 3 (1.4 / min) | 1.83 s (coverage 0.92-0.98, almost the whole shot) | horizontal line of sight (pitch median -3.5 deg) | observation |
| orbit_slow slow orbit (pan with roll change >=10 deg) | 1 | 1 | 1.8 s (coverage 0.90-0.95) | pitch -17 to -40 deg | observation (1 each) |
| tilt up-down tilt | 0 | 2 (0.9 / min) | 1.33 s | pitch median -49 deg (looking downward) | observation |
| pull_out | 2 | 1 | 0.57-0.77 s | - | observation |
| whip (in shot, not at a cut) | 0 | 1 (0.13 s) | - | - | observation |
| 360 Spin, Barrel Roll, ceiling_spin, planet_spin | 0 | 0 | - | - | unknown (the tool has decision rules, none measured in the outputs) |

- General characteristics: slow (<30 deg/s), covering half to all of the shot, with length of the same order as the shot. Fast camera moves (whips, rotations) almost all land on cuts and are already counted as transitions, so they are not counted again as camera moves.
- Framing (for reference, not preference): the view angle of the two outputs (estimated with a flat model) has a median of 120-135 degrees, median pitch -12 to -23 degrees (looking slightly down), and median roll about 0 degrees. The view angle is an estimate from the SIFT rotation solution.
- From version 1.3, a family of equal-ratio-pixel stereographic projections was added (the old version wrote the y-axis scale as fov x aspect, so a real little planet was judged flat) along with the `sg_wide` type; planet / tunnel require |pitch| >= 55 and fov >= 200 (1.4 changed this to fov >= 230 and |pitch| >= 70). 1.4 added a pose plausibility check: frames with flat fov <60, sg fov >=335, or roll jumping >300 deg/s against both neighboring frames with inliers <100 are marked unreliable (when >=50% of a shot's frames are unreliable, the projection is not judged for the whole shot), at the cost that a real little planet with fov >= 335 gets marked unreliable. For vertical video, scale by the original aspect ratio and handle the rotation flag.

## 4. Measurement method and limits

Method:

1. Cut into shots: 30 fps, 320x180 low resolution; ORB continuity (inliers between adjacent frames <8, 64x32 thumbnail correlation <0.6 and a large difference) judges a hard cut; for dissolve candidates, check whether the picture is a linear blend of the first and last frames; light leaks use a sudden brightness rise plus warm shift or extreme brightness; template graphics use dark flat regions. Candidates within 0.5 s are merged into one; a hard cut falling inside a template graphic window is not counted as a cut point.
2. Source and seconds: use SIFT to restore the output to the source clip and seconds in the source panorama (FlowState-stabilized) (rough result as a seed, then refined to 0.1 s with cube 6-face SIFT plus a rotation solve).
3. Orientation: one frame every 0.2 s, SIFT features matched to the panorama, RANSAC solving rotation (Kabsch) and view angle; both flat and stereographic projection models are solved, and coordinates are always panorama coordinates.
4. Camera move: 30 fps ORB adjacent-frame affine (including rotation and scale about the image center; phase correlation if ORB fails) gives speed, then classified: whip (>150 deg/s, <=0.8 s), rotation types, pan, push-pull. Pan speed is converted linearly as "view angle / frame width" and underestimates at the wide-angle edges (a whip negative control of 120 degrees measured only 89 degrees).
5. Masks: feature matching and shot cutting both exclude the outer 8-10% of the frame (the template's torn-paper border jitters frame by frame) and the bottom center (model watermark); cut-point judgment additionally uses the central 72% x 64% region.
6. Reproducibility: BLAS and OpenCV are both set to single thread, and the worker count does not affect results. `--reuse` is supported to reuse source and orientation for shots whose segmentation is unchanged (solving orientation from scratch takes about 10 minutes).
7. Negative and positive controls: known-sample negative controls: whip of known 0.30 s -> judged whip 0.30 s; little planet of known 3.0 s -> judged planet 3.0 s; dissolve of known 0.40 s -> dissolve 0.42 s; light leak of known about 0.50 s -> light_leak 0.48 s; roll rotation across a cut of known 0.60 s -> spin 0.58 s (error -3%); blur ramp -> blur, not dissolve; black-background irregular mask reveal -> graphic_wipe, not spin. Every time the tool changes, rerun all negative controls and regression (column-by-column identical).

Known limits:

- Shots where pose estimation failed: 13 shots in B have no orientation solved at all (insufficient features: close-range selfies, night scenes); the transitions and camera moves of these shots are still judged from relative motion but have no orientation or projection. Frames with a solution: A 83/92 (90%), B 440/646 (68%).
- Speed replay (speed changes) is not modeled, and the source is assumed to play at 1x speed.
- "Unknown" ratio (revision 2): A 0/13, B 1/74 (1.4%). A is 0% because the evidence for all 8 transitions was sufficient; it does not mean the classifications are all correct: zoom and whip depend on speed estimation and hard_cut on continuity breaks, with no second independent criterion for cross-checking.
- Little planet / tunnel can be detected only when feature matches are plentiful; dissolve detection relies on the linear blend of first and last frames and misses when the camera moves a lot; no instance in the outputs passed the test, so the recall for true dissolves is unknown.
- The length of graphic_wipe is inaccurate (a negative control of 0.5 s measured 1.14 s, stretched when a dark shot follows); graphic types (sticker title cards, non-black-background torn paper) cannot be detected. The length of a blur transition counts only consecutive frames with "sharpness below 60% of baseline" and is a lower bound.
- The conclusion on beat alignment is limited by beat detection: librosa's default tempo is 129.2 BPM, while a fine autocorrelation scan gives 128.0-128.2 BPM; the cut period of 1.905 s differs from the bar of 1.875 s by 1.6%, so the phase drifts (the reason R5 is marked unknown).
- Shots in the two outputs with SIFT match score <60: A 1, B 20; the statistics are listed both with and without them.
- The tool does not interpret text overlays on the picture: A has English title cards appearing word by word (white bold, placed on both sides of the subject, changing words with the music, like lyric cards), and B has a sticker title card at the opening; the frequency of title cards and their relation to the beat are unknown.
- Performance lesson: what looks like the algorithm slowing down may actually be the GPU being fully occupied by other work (8K decoding and rendering) with the cuda decode subprocess queuing (only about 1 s of CPU in 35 minutes); time a single shot first (same period, single process) before drawing conclusions. Decoding 8K with many workers (11) at once once hit MemoryError, so use `--reuse`.

## 5. Decoding the on-card analysis files (`.idle_analysis`)

All 121 analysis files in the backup copy were decoded, with 0 exceptions. There is no .proto; fields are inferred from wire structure and value ranges; the community proto confirmed only ResultIndex (APEI=1, CLIP=2, PLANE=3) and the outer message.

File layout (inference): the end has `ALGO` + u32 10000 + u64; the three entries before the end `{1:1|2|3, 2:start, 3:end}` are three byte ranges (APEI / CLIP / PLANE), joined end to end and covering the whole file; 87 files have an APEI region (a block of about 9 KB, `VID_*.insv` file names, constants `30.0` and `2.0`, and the `{start,end}` of each candidate segment), and 34 files have only per-frame records.

| Field | Meaning | Confidence | Basis |
|---|---|---|---|
| `1` of record `3` (per-frame record) | Frame index (30 fps, often a multiple of 15, about one entry per 0.5 s) | medium | increases by 15 within the same group; max/30 does not exceed the video length |
| `2.1` inside the record | Version string `3.5.0` | high | ASCII |
| Subfield `4` | Person (string `adult`): f32 score plus box | high | string |
| Subfields `5`, `6` | Face (string `face`): f32 score plus box; `6` is often an exact duplicate of `5` | 5 high, 6 medium | string; the purpose of 6 is unclear |
| Box `3..6` (double) | x, y, w, h, in 640x640 pixel space | medium | the maximum of x+w and y+h across all is exactly 640 |
| Subfields `12-16` | Quality-type scores in the range 0-10 | medium (range) / low (meaning) | f32, capped at 10, 15 and 16 are mostly constantly 10 |
| Subfield `9` | A value from 0 to 1 | low | mostly near 0 or near 1 |
| Subfields `21`, `22` | 128- and 512-dimension float32 vectors, resembling embeddings | medium | lengths 512 B, 2048 B |
| Subfields `2,3,7,8,10,11,23`, `17`, `19`, `20` | Flags, a 21-dimension vector, constant 2, constant 10 | low | meaning unclear |
| End segment table `{1:3, 2:start, 3:end}` | Suspected highlight candidate segments (frames) | medium | same as `{3,4}` of APEI region `6`, falls within the video length; weak link to the output's selection (R8) |

In total, 121 files hold 19145 per-frame records, of which 5433 have a person box and 3390 have a face box, and the segment table has 665 segments. The daily grouping files `idle_analysis_brief_A/B.pb` are only daily grouping lists (121 clips plus 5 daily groups), with no per-shot in / out, and are **not an editing plan**; the final selection is presumably computed only when the app composes. Analysis files are named `LRV_*.idle_analysis` (they analyze the LRV).

## 6. The insv trailer (exiftool, read-only)

Three insv files from different days were sampled (using only `exiftool -ee -G1 -a -s`, writing no tags):

- All three have an Insta360 trailer (size about 16.2-17.0 MB).
- **Gyro: present.** Per-entry `TimeCode` + `Accelerometer` (g) + `AngularVelocity` (rad/s scale), at about 1 kHz; exiftool warns "data too large, processing only the first 20000 entries", covering only the first about 20 s (the one with 16831 entries is complete). There is also a per-frame `ExposureTime`.
- **GPS: none** (consistent with "360 video yields no GPS").
- **Highlight flags, APEI, trajectory segments, auto-edit metadata: not listed by exiftool** (13.59 does not parse these record types; the community lead `EXTRA_TYPE_HIGHLIGHT=10, APEI=26, TRAJECTORYSEGMENT=31, AUTOEDIT_META=33` was not verified on a real file); "not listed" does not mean "does not exist", so mark **unknown**. Of the trailer's 16-17 MB, gyro is only about 1.1 MB, and what the rest is cannot be determined.
- There are also Model, SerialNumber, Firmware and PreviewTIFF (a thumbnail of about 1.2 MB).
- Significance: gyro can serve as the motion source for automatic scoring (replacing optical flow), but exiftool covers only the first about 20 s; a complete reading needs a separate trailer parser.
