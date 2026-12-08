# Travel video pipeline: staged flow from footage to delivery

Take travel footage (360 video, phone photos and videos), find the direction by asking the user questions back, and cut one landscape long video plus several vertical shorts. This is the generic flow; scripts are described by function only, and actual paths and parameters live in the local layer.
For general editing rules see `house_rules.md`, `editing_grammar.md` and `shorts_collage.md`; for 360 export and Studio operation see `operation_playbook.md` and `formats_export.md`; for ffmpeg pitfalls see `ffmpeg_pitfalls.md`; for narration and subtitles see `voiceover_subtitles.md`; to turn a fixed shot into multi-angle see `multi_angle.md`.

## 0. Default deliverables and premises

- **One landscape long video** (16:9, 8-15 minutes, for video platforms) plus **2-3 vertical shorts** (9:16, 30-75 seconds, Shorts / social).
- **Long-video sound = AI narration as the main voice**, with music underneath that ducks automatically during narration. At the start, produce sample clips so the user can pick a voice.
- **360 stitching is exported with Insta360 Studio**. Studio has no command line, so the agent automates it through computer use (the user handles only things nobody else can do, such as permission windows and screen lock). The Media SDK requires an application and has restrictive terms; until that is decided, keep using Studio or cloud export.
- Footage lives on an external drive whose drive letter may differ each time, so ask at the start. The project folder goes on the external drive, large files stay off the system drive, and finished videos go in a fixed output folder.
- Tool list (functional descriptions; actual script names and paths are in the local layer):

| Function | Description |
|---|---|
| Import | Copy footage into the project's `raw/<name>/`, keeping original file names and comparing sizes; stop if space runs out |
| Inventory | Build `inventory.json`: capture time (EXIF -> file name -> modification time), GPS, length, whether 360, and the paired LRV proxy file |
| GPX alignment | Use the phone GPX to fill in each item's GPS, altitude, speed and movement mode (stationary / walking / riding / vehicle or boat) by time, and split scenes at "20 minutes apart or 800 m apart"; GPS already in the camera is not overwritten |
| Thumbnails and sheets | A 5-cell sheet per file and a 24-cell sheet per day; thumbnails are named by **original file name**, not list number (after the list is reordered, old thumbnails get misused) |
| Flat framing (reframe) | Convert 360 panoramas to flat clips by keyframes; supports vertical sizes, little planet and speed changes |
| Beat extraction | Music BPM, every beat, downbeats, loudness per bar (to find the chorus) |
| Narration | Produce sample clips; produce the official version sentence by sentence and record seconds and word-level timestamps |
| Assembly | Assemble the finished video from the edit list (EDL): video, photo Ken Burns, title cards, subtitles, narration, music sidechain ducking, -14 LUFS, chapters, QA contact sheet |

## Stage 0: Kickoff

1. Read the project's status record.
2. Ask where the footage is: external drive, camera SD card or an already-copied folder, where the phone photos are (cloud album or folder), and **whether there is a phone GPS track (GPX)**.
   - **Remind before departure**: have the phone run a tracking app (OsmAnd or any other) for the whole trip, one point per minute, and export the GPX on return. On one past trip, none of the 360 and flat videos carried GPS, and shop names could only be worked out backward from signs and expense records; with a GPX, places can be filled in directly by time. (Source: a Threads post on organizing travel footage, 2026-10)

## Stage 1: Organize footage (fully automatic)

1. **Copy the whole card first**: copy the SD card's DCIM into the project's `raw/x6/` (comparing sizes file by file), then spot-check a few files with SHA-256, and from then on read only the copy (a multi-day trip can come to several hundred files and over 100 GB).
   - If you want to back up the camera's analysis-files folder on the card (`MISC/.analysis`), put it elsewhere and **not in `raw/`**: the inventory script does not exclude it and would collect the daily cover pngs inside as photos, stretching the time range (once by several days).
   - Plug the SD card into a card reader rather than connecting the camera over USB (no camera battery drain, no worry about dropped connections); if the camera connects over MTP and has no drive letter, the card must be pulled.
   - **Do not format the card until the finished video is settled and the user has confirmed.**
   - A laptop short on space can use "read-only source" mode: inventory reads the card's or camera's DCIM and the phone folder directly, read-only, thumbnails go through LRV proxy files, and the project folder holds only small files such as lists, thumbnails, narration and finished videos.
2. **Give the local time offset at inventory**: the QuickTime time of X6 video is **UTC**, while photo EXIF is already local time (the script does not add to it). So even if the camera is set to local time, give the local offset (for example +2 for a destination at UTC+2), **never 0**. First check one clip to see whether the time is plausible; the file-name time is the camera clock and may differ from the inventory by 1 hour (if the camera clock seems to still be on the departure location's time, it will be so all day).
3. **If there is a GPX, do GPX alignment**. GPX is UTC, and the offset follows the **shooting location**, not the camera setting. Look at the output "newly filled GPS / still no GPS" and the time range: if the track period does not match the footage, the offset was usually given wrong.
   - If there is no GPX but there is a map timeline export (JSON), first convert it to GPX (handling the three record kinds visit, activity and timelinePath). The timeline file is the whole history, so **take only one day before and after the trip dates**; relax `--max-gap 600` during alignment. Coordinates at stay points lag (the scene coordinates are still at the previous place), so **take place names mainly from on-screen markers and coordinates as support**. For time calibration, find shots that have camera GPS and compare (a difference of about 76 m from the nearest timeline point counts as a match).
   - Skip only when there is neither a GPX nor a timeline; the scene is then judged from the timeline at the labeling stage.
4. Produce the thumbnail sheets.
5. **Per-file labeling**: dispatch sub-agents to view the sheets (split by day among different agents, with non-overlapping file ranges; if there is a scene table, split by scene and give each scene's coordinates and movement mode too, so place judgments are more accurate). Output per file: description, place, people (two-person group photo / single person / nobody), picture quality, whether hero, highlight time points, and directions worth looking at in a 360 clip (front / back / left / right / up). Merge into `labels.json`.
   - **When there are many videos (hundreds), also run a "highlights scan"** (a single pass can judge hundreds of clips): first produce sheets, per-frame displacement and a volume curve -> batch them -> one judging agent plus one reverse-check agent per batch, and a completeness review at the end -> aggregate into a final table, with each segment tagged with a role: `primary` (first-cut priority), `backup` (repeat of the same scene), `drop` (overturned or scored 2 or below); segments where the camera moves and the subject does not are tagged `use_as: detail_insert`, `max_len: 2.0`; then produce a phone-friendly list and push it to the user. All later shot selection reads the final table.
6. **Reverse-geocode place names**: for items with GPS (camera or GPX), reverse-look up and fill in place names; one scene shares one place name and needs one lookup. Where there is none, rely on the timeline and the picture, and mark uncertain ones UNKNOWN for the user to fill in. **Movement mode can be used directly to pick footage**: "vehicle or boat" segments suit transit transitions and Hyperlapse, and "stationary" segments are the main substance of meals and sights.

## Stage 2: Ask about direction (click-to-choose questions, at most 4 per batch, recommended option first)

First report the organizing result in plain language: number of days, places, total footage length, hero count, which days have little footage. Then ask in batches:
- **Batch 1**: long-video length, overall tone (relaxed vlog / cinematic documentary / food-oriented / chronological), narration person and tone, music source (original generated / a specified existing file; **do not offer Insta360 Studio's built-in music and sound effects as an option**, since their license is non-commercial only).
- **Batch 2**: segments or moments that must be included, pictures or people that must not appear, whether to include a trip-cost card at the end, and a theme for each short (for example one on food, one on a signature activity, one on the scenery).
- **Batch 3**: narration voice (first run narration samples and push them to the user to pick), title card style (collage clashing colors / clean white text).
- **Decide engineering details yourself; do not ask about them. Do not ask what can be found from the footage.**

## Stage 3: Story structure and export list

1. **Story structure**: chapters (by day or by city), key shots per chapter, narration script (1-2 lines per sentence, matched to the picture, not stating what the user already knows), and short storyboards. Show the user once before continuing.
2. **Studio export list** (the agent operates Studio by computer use to export):
   - List only the chosen 360 files, sorted by file name.
   - Studio settings: choose AI for stitching, turn on FlowState stabilization, declare in the software if a lens guard is used, export **360 panorama MP4, H.265, highest bitrate**; use 5.7K or above for the long video, and 8K if a 4K output is wanted. A panorama export needs a separate 2:1 project (Project -> New item); an existing flat project cannot have its ratio changed.
   - 8K panorama export got stuck at 0% twice on a Windows laptop with a 6 GB graphics card, so cloud export is an alternative; on an Apple-silicon desktop it was tested normal (2:1 project, FlowState, 8K 30fps H.265 at about 186 Mbps, about 2 minutes of footage exported in 3.5 minutes).
   - For shots that need precise subject tracking, use Deep Track in Studio to export a flat clip directly (tested to work on X6 8K 360; a 2026-12-04 Mac check kept the target near the centre, with only a small view change; large turns untested), and note the file name.
   - Export to the project's `equirect/` with file names kept as they are; with "multiple separate clips" export, file names become `<name>-clipN` and must be matched back to the original by length or sound; the `-clipN` number is timeline order, not the order added.
3. **After export, check that the file count and lengths match the list.** Studio eats about 2.98 seconds at each end of 29.97p 360 clips longer than about 10 seconds (a 4.2-second clip and 50p clips are not eaten), so before using original-clip times, first align the exported clips back to the original clips' times by **audio cross-correlation**.

## Stage 4: Editing

1. Per the labels and storyboard, save each 360 flat framing as a flat clip; 1920x1080 for the long video, 1080x1920 for shorts.
2. Extract beats from the music; cut points and chapter changes are derived from beats (rules in `editing_grammar.md` and `audio_sfx_music.md`).
3. Produce narration and schedule it onto the timeline by each sentence's seconds; **narration does not sit on top of dialogue or important live sound**.
4. Write the EDL (one for the long video and one for each short), and first output a 720p review version.
5. Give it to the user to review: describe problems by **time point** (for example "the passage at 0:43 is too long"), then output the official version after fixing.
6. After output, look at the QA contact sheet and measure loudness and length; **personally view once, in the official version, the pictures with the most text and the ending**.

### Framing and camera moves

- View angle for 360 clips: 90-110 degrees is most natural, and beyond 120 degrees it starts to distort. 8K framed at 90 degrees leaves about 2.7K of detail, so the long video can be output at 1080p or 4K, but do not enlarge digitally any further.
- Set only 2-3 keyframes per segment; use ease-in and ease-out for camera moves; little planet and 360 flip transitions combined must not exceed 3-4 in the whole video, since too many cause dizziness.
- Walking and riding clips: put the subject on a third line and leave room in the direction of travel.
- 360 clips with people: the framing must include the person's body and feet, not just the top of the head; when the person is at the bottom edge, lower the pitch or widen the view. After choosing the framing, first grab one frame to confirm the whole body is visible, then set keyframes.
- If the same place has day and night segments, make a day-to-night transition.
- Hyperlapse speeds up an ordinary 360 clip about 16x; timelapse and trains can use segmented speed changes.
- Framing quality ceiling = fov x 7680 / 360; keep a yaw / pitch / fov record for each shot (needed for later upscaling and redoing).

### Pacing and structure

- Within the first 5 seconds give the strongest picture or a one-line hook; do not start slowly at the airport.
- Each long-video chapter: place-name card -> empty establishing shot -> people in action -> details (food, signs) -> reaction shot. 
- Cut points land on the music's beats; chapter changes land on downbeats or section starts. At the end, let the audio fade to 0 and then add 1 second.
- **Cut out all fast whip movements**: fast whips, sharp turns and shaking of the camera never go into the video. The X6's gesture to stop recording is two quick shakes, so the end must always be trimmed and the head checked too. Detection: compute per-frame displacement to find spikes, keep in and out points about 0.3 seconds clear of the spikes, and confirm by grabbing frames.
- Do not hold one shot too long: for shots with no action or speech, aim for 4-6 seconds, and even a 360 look-around should not exceed about 8 seconds.
- **Use a small number of transitions and effects in the first version**: a flash-to-black of about 1 second at chapter boundaries, film light leaks, overexposure; do not hard-cut the whole video (once, because the storyboard said "mainly hard cuts", the user pointed out that no transition effects were used, and also that it was a pity not to use Studio's built-in features).
- **Pick the most valuable few seconds of a long clip**: watch the whole segment and choose the part where "something is happening" (the train pulls in, starts, passes; a person turns their head, laughs, finishes a sentence; a hand action is completed), and do not simply cut from the clip head or the thumbnail highlight frame. Shots that capture only still things are not good shots; discard the whole shot and use another clip of the same scene that caught the action. For subjects that naturally do not move (a statue, a tree, a building) with only the camera moving, use as a 1-2 second detail insert placed between shots in which people are moving. For action shots, trim the lead-in and keep only take-off to landing (the same for running and turning; this is an extension of the practice, not the user's own words). Method: grab a frame every 1-2 seconds to view the action, combine it with per-frame displacement to find segments where "the subject moves and the camera is steady", then avoid the whip spikes.
- **Sound**: when someone in the video speaks to camera (a companion, yourself, a shopkeeper), duck the music a further 8-10 dB ("slightly" lower, not mute), bring the original sound to the foreground, with speech about 8-10 LU above the music; the music begins to duck 0.4 seconds before the speech and returns to its original volume within 0.8 seconds after. How to set the spans: first use scene detection to find cut points, then check the 0.1-second volume curve to confirm where speech starts and ends; in noisy environments speech recognition hallucinates and its timestamps cannot be trusted, so do not use it to set spans. Sweep the speech list over the whole video (judge every shot with a human voice once), and after adding any missed ones, re-check whether the out point cuts mid-sentence. Shots with music playing in a shop or on a plane risk being claimed by Content ID, so lower the live sound a further 12 dB or cut it. Acceptance: measure with separate stems the loudness difference of "original sound minus music" in speech segments, and put it in the report. Shots with speech must wait until the words are finished before cutting, with the out point about 0.3-0.5 seconds after the last word ends.
- **Group photos first**, and 1-2 personal photos per video is enough; travel companions are protagonists too (their solo shots, back views and footsteps can be used more, not limited by the personal-photo rule, which governs only the user's own personal photos). Use few photos without people. The rhythm must be fast, with similar pictures flipped through on one beat; use plenty of video footage, not just photos.
- **Faces and license plates are in principle not covered**; exception: blur the faces of minors who appear (case by case; whether to make it a general rule is pending the user's confirmation). On-screen text is mainly Chinese and English, with no local-language text (the font may lack glyphs). The trip-cost card states only the total self-paid amount, not purchases made on others' behalf. Do not write what the user already knows.
- **Settled style example**: collage paper feel, big clashing-color English place names, torn-edge title cards, photo-print entrance, beat-synced fast cuts (see `shorts_collage.md` for details).

### Division of labor between the local master pipeline and Studio (one actual approach)

Editing, grading, title cards and mixing all happen in the local master pipeline; Studio does only the 360 clips (2:1 project, FlowState, export an 8K panorama), then the original clips' times are recovered by audio cross-correlation, and finally flat framing is done locally. Reason: Studio has only one audio track, its built-in music is non-commercial only, speech segments need music ducking, and when the screen is locked automation cannot see the Studio window and editing stops midway. This is an approach, not a ruling; when the user asks, Studio can still finish the whole video (FlowState, keyframed camera moves, built-in transitions and effects, subtitles) and export 1080p locally (about 5-7 minutes).

### Technical pitfalls (specific to the travel pipeline)

- **v360 must use `reset_rot=1`**, otherwise each move command stacks on the previous one.
- **During assembly, text overlay on video and audio mixing must be split into two ffmpeg commands**; combined, they block each other and the output is truncated.
- **Do not use loudnorm for loudness**: after gain on speech or narration segments the true peak binds, and two-pass `linear=true` silently falls back to dynamic. Always use ebur128 measure -> fixed gain plus `alimiter` (`level=disabled`) -> measure again, fine-tune at most 3 rounds; target -14 LUFS, true peak <= -1.5 dBTP.
- **Unify color tags before joining**: photos and every video segment use `-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -chroma_sample_location left`, otherwise every join drops 1 frame; before release check that frame count = length x 30 and all timestamp intervals are equal.
- **Photo push-in uses perspective**, not zoompan; zoompan with `s=WxH` distorts, and for panning use crop with a t expression.
- **Frame grid of a 30p output**: in points of 29.97p footage must align to the source frame grid, since landing on a half frame makes the flash-black one black frame longer. Converting 50p footage to 30p has a fixed 2-2-1 stutter (to get it fully smooth, try minterpolate, which is untested and risks distortion).
- Before deleting any footage or intermediate file, confirm and back up first; intermediate files can be rebuilt, and **original footage is never deleted**.
- The X6's metadata (gyroscope, GPS, time) must be verified the first time real footage arrives and written back to the record; the LRV of a 360 clip is dual fisheye and the LRV of a flat clip is 1280x720.

### Automatic narration subtitle timing

The narration script writes word-level timestamps into the narration JSON's `words`; adding `auto_captions: true` (optional, off by default, with a subtitle position optionally set) to the EDL's narration item makes the assembly script split short sentences by punctuation and lay out subtitles automatically; alternatively the timing script can output captions items to paste in by hand. When an old narration file has no words, allocation is proportional to character count.

## Stage 5: Delivery

- **Do not push video to the phone** (too large, the phone cannot preview it): delivery = a clickable local path, synced to a cloud folder when needed. Thumbnails, chapter text, titles and descriptions can be pushed to the phone.
- Upload to a platform only when the user says so explicitly, as a private upload.
- At the end, ask the user whether to clean up leftovers (intermediate files, duplicate outputs, test projects); leave original footage untouched.
