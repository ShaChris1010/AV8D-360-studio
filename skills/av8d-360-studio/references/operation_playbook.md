# Operating Insta360 Studio with computer use

Insta360 Studio is a Qt/QML desktop app. Accessibility trees expose almost nothing, so an agent drives it by **screenshot -> zoom -> click/drag -> read back**. These rules were learned from real edits on Studio 6.0.x (Windows). macOS differs in several places; what was observed on a Mac is in section 7.

## 0. Before touching the app

1. Run `scripts/av8d_env.py --json` to learn the Studio version, UI language and where `translations/` lives.
2. The UI language decides every label you will see. Look labels up instead of guessing: `scripts/studio_labels.py --find "Motion Blur" --to en-US,zh-TW,zh-CN`.
3. Ask for computer-use access to the app named exactly "Insta360 Studio". If access is denied, stop and tell the user; do not fall back to raw input-injection scripts.
4. Never sign in, sign out, change account or subscription settings, or change global preferences (language, cache folder) unless the user asked.
5. Work in a **new project**. Never edit the user's existing projects unless asked by name.
6. When Studio asks to auto-import footage from a connected camera/card, or to update, choose "later".

## 1. Loop discipline

- One action, then a screenshot or zoom to confirm. Batch only sequences whose outcome is certain.
- Read numbers back after typing them (timecode, yaw/pitch/FOV, speed). The first field edit right after moving the playhead sometimes does not stick.
- If a screenshot is black, wait ~3 s and capture again.
- The preview canvas often shows a stale frame after you click the ruler. Judge effects from an exported test clip, not the preview.
- Speed changes, Motion Blur, optical-flow interpolation and Direction Focus audio are visible **only in the exported file**.

## 2. Timeline handling

| Task | How | Quirk |
|---|---|---|
| Set in/out on a source clip | Media player: arrow keys step 1 frame, Shift+arrow 10 frames; then set in/out | The first click or drag after selecting a row in the media list is often swallowed: click once to focus, then act. Timecode fields do not accept typing. |
| Import footage | Import button; in the OS file dialog paste the **full folder path** into the File name field and press Enter before picking files | Observed: the import dialog reopens in the folder used last time (any project, any earlier session) and shows its file names. Navigate away first so nothing from an unrelated folder is picked or read. |
| Add clip to timeline | "+" button (bottom-right of a thumbnail on hover) | Spot-tested: with the playhead past the end of the video, media is appended to the main track. Other items follow their own rule, see section 3. The media library keeps items imported by earlier projects, so the same file name can appear twice from different folders: click the item and check **Media Info -> File Path** (zh-CN 媒体详情 -> 保存路径) before adding it. |
| Select a clip | Click the clip, then click its label strip again | The first click often only moves the playhead; the clip is selected when a yellow frame appears. |
| Split | Ctrl+B on Windows. On the Mac, Cmd+B did nothing; use the toolbar Split button (section 7, "Split / trim / undo") | On Windows, Ctrl+B splits at the **yellow hover preview line under the mouse pointer, not at the playhead**. To cut at a given time, park the mouse on the clip at that time, then press Ctrl+B. Where the Mac toolbar button cuts (pointer or playhead) was not checked. The preview canvas also follows the mouse, so move the pointer off the timeline before judging a screenshot. |
| Trim | "Trim end (W)" removes the part of the selected clip after the playhead and ripples later clips left. | |
| Move text / effect / audio segments | Press and hold ~0.5 s, then drag in several small `mouse_move` steps, then release | A single fast drag usually only selects. Dragging snaps to nearby edges, often 1-2 s off: drag again to fine-tune. |
| Make text track visible | Drag the divider between preview and timeline upward | The text track can be hidden above the effects track when the timeline is short. |
| Reframe fields (pan/tilt/roll/FOV) editable | Playhead must be **inside** the selected clip | A single click does not enter edit mode: **double-click** the number, press End, Shift+Home, paste or type the new value, then **Enter**. If the field is not in edit mode, Ctrl+A selects the whole timeline and typing "-" zooms the timeline. Confirm the caret first. |
| Keyframe curve | Playhead must be **between** two keyframes | With existing keyframes, changing a value auto-creates a keyframe at the playhead. The first click on a curve icon is often swallowed (especially right after clicking the ruler): click again and read back. The icons have no tooltips; see `camera_moves.md` for which is which. |
| Text | Click the text box, End, Shift+Home, paste, then **Tab** to apply | Triple-click does not select all (pasting then appends to the old text); double-click selects only part of a number. Select the text segment on the timeline before changing size/position. On the Mac (6.0.8, full-screen control) triple-click, Cmd+A, typing and Return replaced the text, and the export showed the new text. |
| Audio fade / volume fields | Same select-and-paste method, then **Enter** | **Tab does not commit** these fields (it does for text). |

## 3. Library items (transitions, effects, stickers, music, SFX)

- Items must be downloaded first: click the small download badge on the thumbnail. The badge may appear only while the mouse hovers over the thumbnail; after the download the same spot becomes a yellow "+" (Add to timeline).
- Where "+" puts an item (spot-tested on 6.0.8): effects, text and sound effects start at the **playhead**; filters and camera-movement templates apply to the **clip under the playhead**; music is always appended **after the last item on the audio lane**, not at the playhead (and can lengthen the project if it runs past the last video clip).
- Sound-effect thumbnails are **preview buttons**: pressing the thumbnail plays it. Grab the item by its **name label** to drag.
- Transitions: drag the thumbnail onto the **joint** between two clips; `left_click_drag` works. Transitions overlap the two clips and do **not** change total length, so captions keep their timing. Panoramic transitions need two adjacent 360 clips with >0.2 s of continuous clip at the joint.
- Effects and SFX: use segmented drags (`left_mouse_down` -> several `mouse_move` -> `left_mouse_up`); on Windows, one-shot drags fail. On the Mac (2026-12-04, full-screen control) a single `left_click_drag` from the thumbnail onto the clip worked for an effect and for Default text; each got its own track, and the effect started at the drop point. Clicking a downloaded effect thumbnail only plays a preview in the player ("Previewing") and adds nothing.
- An effect dropped near the end of the timeline can extend total length: split at the old end and delete the tail; drag the effect's right edge to shorten it.
- Duration fields in the right panel accept direct input after a double-click.

## 4. Audio

- The timeline has **one music/audio lane** and its items cannot overlap. Spot-tested: "+" on a sound effect with an empty lane puts it at the playhead; dragging a second item onto an occupied spot is refused ("not enough room on the track"). Place short sound effects first and the music last, or trim the music. To layer SFX over music, export from Studio and use `scripts/post_audio.py`.
- Clip volume, fade-in and fade-out are set per clip in the audio panel ("Basic adjustments"); type seconds and press **Enter**. Mute the original camera audio if only music is wanted.

## 5. Export

| Step | Detail |
|---|---|
| Open | Ctrl+E (Cmd+E on Mac, unverified) or the Export button |
| Range | Full timeline, or Mark area for quick test renders. The range choice appears **only after marks are set**; observed with no marks: the dialog shows just the duration and exports the full timeline. |
| Mode | Single Clip (one file) or Multiple Clips (one file per clip; text/audio dropped) |
| Type | Decided by the project ratio, not chosen in the dialog (observed on 6.0.8): a flat project exports flat video with the current reframing; a **2:1 (360 Panorama) project** always exports 360 equirectangular (globe icon beside the preset dropdown). Do not look for a "Video / 360 Video" switch. |
| Resolution | The list offers 1080P / 2K / 4K / Custom - **no 720P**. For a small test render choose Custom and enter width x height (type, then click an empty label to leave the field; do not press Esc or Enter in the dialog). Changing the project ratio swaps width and height. |
| Remembered values | The dialog keeps the last export folder across projects (the import dialog does the same, see section 2). Check it before exporting a different project. |
| Folder | Do not type into the folder picker's Folder field (it may not accept paths, and computer-use tools can refuse typing there): click the drive in the left pane, then double-click down level by level; once inside the target folder, leave the Folder field empty and press Select Folder to pick the current folder (observed). If an input method editor is active, typed Latin text can be swallowed: paste the file name from the clipboard. |
| Run | Export runs in the background task center (top-right icon with a counter). |
| Duplicate name | Choose overwrite; the first click is sometimes ignored, click again. |
| Stuck export | The Task Center percentage is unreliable (it can show 0% while the file grows). Judge by the output file size: same percent for >5 min **and** a file that stops growing means stuck. Then close the project, quit Studio (confirm the "unfinished export tasks" prompt); if the main window says "not responding", end only the `studio-exporter-service` process (filter by process name first, then PID); reopen (edits and the marked area are kept) and export again under a **new file name**, with a different setting (for example a lower resolution). Do not re-queue the same settings. Stuck exports leave a tiny (tens of bytes) mp4 behind; it is not cleaned up. |
| Speed | 1080p flat export of ~100 s took ~5-7 min on a mid-range GPU; 8K panoramic exports with stabilization are far slower (consider cloud export if the user has it). Observed once on a 6 GB-VRAM laptop GPU: an 8K (7680x3840) panoramic export of a 3 s range sat at 0% for over 5 min on two tries (GPU memory almost full), while the same range at 4K (4320x2160) finished in seconds. Cause not proven (5.7K was not tried); try 4K first on a modest GPU. Apple-silicon desktop (2026-12-04): a 20.4 s 1080p30 H.265 export at 114 Mbps, with an effect, a text segment and a Deep Track span, finished in under 10 s. |

## 6. Verification after export

1. `scripts/probe_media.py out.mp4 --json`: resolution, fps, duration, 360 metadata. If ffmpeg touches the file afterwards, check metadata again (`formats_export.md`, "360 metadata").
2. `scripts/qa_sheet.py --input out.mp4 --times ... --out sheet.jpg`: check every caption, transition and key moment at its timestamp.
3. Loudness: `ffmpeg -i out.mp4 -af ebur128 -f null -` (target about -14 LUFS for web).
4. Report what was verified and how; do not claim success from the export dialog alone.

## 7. macOS notes

Observed once on Studio 6.0.8 (macOS, Apple silicon, zh-TW UI) while cutting a 21-clip flat project. Treat as spot-tested.

| Topic | What happened on the Mac |
|---|---|
| Accessibility tree | Unlike Windows, buttons, text fields and dropdowns are exposed. Background (per-app) control can click buttons and overwrite text fields. |
| What needs full-screen control | Dropdowns (frame rate, ratio, export settings) and the macOS open/save panels do not respond to background control. Pressing Esc in the New Project dialog closes the whole dialog. In the first session the reframe number fields also failed in background mode; in a second session they worked (see "Background editing pass"). |
| Background editing pass | A second session re-edited an existing project with per-app (background) tools only: select a clip, Trim beginning / Trim end buttons, extend a clip by dragging its edge in small steps (later clips ripple right), timeline zoom -/+ buttons (the playhead keeps its screen position while zooming), click the ruler to move the playhead and read the timecode back, reframe fields, LINEAR / MEGA buttons, dragging transitions from the library, the transition duration slider, and Export. Arrow keys did not move the playhead in background mode. Reframe fields: click once, double-click, write the value with the per-app type tool in replace mode, then press Return at the same point; with keyframes present a new keyframe is created at the playhead. Not reliable: on 2026-12-04 (same Studio 6.0.8) the background tools could not write the reframe fields (three methods), could not open the file panel, and refused the timeline ruler and the resource tabs (Media, Effects, Text) as a canvas without accessibility actions; only real buttons worked. Plan for full-screen control for reframe values and library work. |
| Export file name | The file-name field in the Export dialog did not accept typed text in background mode. With a file of the same name in the folder the dialog pre-filled "name(1).mp4"; export under that name and rename the file afterwards. |
| Reframe "Distance" | Distance 0.95 bent the view into a bowl (little-planet-like); 0.4 looked natural. Spot values from one 360 clip. |
| Transition names (zh-TW) | Basic and Effects categories include 閃黑 (dip to black), 過曝 (overexposure flash) and 膠片漏光1-4 (film light leak). Thumbnails need a download first; dropping one on a joint did not change total length. A 0.8 s 閃黑 showed its dark part for about 0.5 s in the export. |
| Timeline time to source time | To find a detail (a wave, a light flash) in the original file for a re-cut, do not assume the clip's in-point from memory and do not align by the export's audio (the camera lane is usually muted or carries the music). Correlate the per-frame mean luma of the lower frame (road) of the export against a fixed forward view of the original (`v360` equirect to flat), restricted to the wide shots, and confirm with two visual landmarks (gantry, turn). 2026-12-13 (X6 night ride): a remembered offset of +17.5 s was wrong; correlation gave +16.3 s and landmarks +16.4-16.6 s. |
| Screen top-right | Full-screen clicks near the top-right corner (Export button, right-panel tabs) can be refused as the desktop menu bar. Release full-screen control and click through the per-app tool in window coordinates; the two modes cannot be mixed without releasing first. |
| Paths in the open panel (Import) | Cmd+Shift+G opens the "Go to folder" sheet. Clear the field first (triple-click it, press Delete), enter the folder path, read the field back, then press Return. Entering the path: a Cmd+V paste worked in one session but did not replace the old path in another (three tries); typing into the cleared field was accepted. An active CJK input method scrambles typed Latin letters (digits are fine), so check the input source before typing. |
| Folder picker (Export path) | Cmd+Shift+G did not open the "Go to folder" sheet (two tries). Click the volume in the sidebar, click down the column view to the target folder, then press Open. |
| Add to timeline ("+") | Inserts at the **playhead**, not at the end. With the playhead at 0, add clips in reverse order. In a new, empty 2:1 project (2026-12-06, full-screen control) the "+" on a thumbnail added nothing; dragging the thumbnail onto the timeline worked. Read the timeline back after adding. |
| Split / trim / undo | Keyboard Cmd+B and Cmd+Z did nothing in this session. The toolbar buttons work and show tooltips: Split (⌘+B), Trim beginning (Q), Trim end (W), Undo. Trims ripple later clips left. |
| Reframe number fields | Click once, wait about 0.6 s, then double-click to enter edit mode. Double-click selects only the integer part. Cmd+V does not paste; BackSpace and typed digits work. Typing "-" outside edit mode zooms the timeline, so write -30 as 330. |
| Multi-turn angles | Values above 360 are shown as turns ("1 x 25.7°"). Keyframes interpolate by numeric difference: 330.7 -> 25.7 spins the long way; use 385 for a 55° turn. |
| Keyframe curve icons | Show tooltips on the Mac (the fifth icon is ease-in-out). |
| Flat clips | No stabilization at all. The Imaging tab has Auto Horizon Leveling (toggle plus angle slider; it crops). FlowState exists only for 360 clips. |
| Timecode | HH:MM:SS:FF with FF counted at 50 per second when 50p clips are in the project. Checked again in a second session from export lengths: lengthening the timeline by 12 frames added 0.233 s to the exported file (50 per second gives 0.24 s). Do not assume 60 or 30 from the export frame rate. |
| Export frame rate | With project frame rate "Auto" and 50p clips added, the dialog defaulted to "match project 50.00". The list offers 24 / 25 / 29.97 / 30 / 50 / 59.94. |
| Export bitrate and speed | The bitrate slider goes up to 200 Mbps and warns when above the source bitrate. A 106 s 1080p30 H.265 10-bit export finished in about a minute. No watermark by default. |
| 360 clip length | One .insv clip showed 19.62 s on the timeline, while ffprobe reads 25.59 s from the file. The export matched the timeline (19.6 s). Measured later by audio cross-correlation against the source: two 29.97p X6 clips (25.6 s and 13.0 s) lost 2.98 s at the head and about 3 s at the tail; a 4.2 s 29.97p clip and two 50p clips (60.0 s and 33.7 s) kept their full length. An 8.1 s 29.97p clip showed 5.1 s on the timeline; audio cross-correlation put its start about 0.1 s into the source, so the 3 s were all lost at the tail. Find the head offset from the audio before using source times. |
| One-frame hold at joints | In a 1080p30 export (15.33 s, only 458 frames instead of 460) every joint showed a one-frame hold, made in two ways. At the two plain joints between separate clips, the file holds a real duplicate frame. At the two splits (one in the middle of a keyframed pan, one under a transition) the file is variable frame rate: one frame is missing and the timestamps jump 66.7 ms (under the transition the gap sat at the start of the transition, not on the split). The first two frames of the export were also identical. Viewers see a short stop either way; tools that count frames or decode with `-fps_mode passthrough` will be off by one. Find gaps with `ffprobe -select_streams v:0 -show_entries packet=pts_time` (intervals above 0.034 s at 30 fps). |
| Import from a folder | The import panel accepts a whole folder: select the folder in the column view and press Import. Inside the folder, Cmd+A and Shift+click did not select several files (the panel looked single-select). Symlinks to the real files work. A split recording (two consecutive .insv files) became one library item. |
| 360 panorama project | Project > New (Cmd+N) offers "2:1 (360 panorama)" in the ratio list. The project-info "Change" dialog of an existing flat project lists only flat ratios, so a flat project cannot be switched to 2:1. Both dialogs need full-screen control. |
| Stabilized panorama export | In a 2:1 project, each 360 clip had FlowState on by default (options: direction lock, tilt restore, shake restore; all off). Export > "Multiple clips" wrote one file per clip, named `<name>-clip1.mp4`, `-clip2.mp4`… in timeline order, not in the order the clips were added; check each file by length or audio before use. 8K (7680x3840) 30 fps H.265 186 Mbps, about 2 min of footage, took about 3.5 min on an Apple-silicon desktop. The output is level and stabilized, ready for a local reframe (ffmpeg v360 `input=e`). |
| Cut accuracy | Cut points in the export drifted from the timeline read-back by up to -0.35 s over 20 cuts. If later steps depend on cut times, re-detect them from the exported file (for example ffmpeg `select='gt(scene,0.2)',showinfo`). showinfo prints at the info log level, so `-v error` hides its output; use `-hide_banner` instead. |
| Card as media library | The left panel listed the SD card as "Camera01" (DCIM/Camera01; thumbnails with short names such as VID_315.mp4). Adding clips from it avoids an import. In/out marks set on a library item persisted on that item. Work stopped when the card was removed: for long jobs, copy the footage to a drive and import from there. |
| Time per clip (21-clip project, 20 flat + one 360) | Add a clip: about 3 s. Auto Horizon Leveling: about 8 s. Trim with read-back: 20-40 s. One 360 reframe with keyframes: about 10 min including mistakes. |
| Screen lock | While the Mac was locked (screensaver with password after about 10 min idle), per-app tools could not see Studio's window or were refused, and a batch stopped halfway. Check the lock state before a long batch (`ioreg -n Root -d1` shows `CGSSessionScreenIsLocked` while locked). Never type the password; keeping the Mac unlocked is the user's decision. |
| User at the Mac | A timeline clip was undone and the window minimized, probably because the user was using the Mac at the time. If the timeline changes unexpectedly, stop, release the app and re-read the timeline before continuing. |
| Delete a project | Home > My Projects, right-click the project thumbnail > Delete project, then confirm the dialog (it warns the edit cannot be recovered). The thumbnail gets a yellow outline when the menu opens; check it is the intended project before confirming. The menu bar has no delete command and per-app background tools refuse context menus, so this step needs full-screen control. Studio removes the project folder under `~/Documents/Insta360/Studio/TimelineProject/<name>/` at once and does not use the Trash: copy that folder somewhere first, and only delete projects the user named. Verified on 2 projects (folders gone from disk). |
| Full-screen control requests | Each request asks the user. When a request timed out (user away or approval not clicked), the next request after the user replied was approved. Wait for a reply instead of re-sending. |
| Coordinates after switching control mode | A per-app (background) screenshot and a full-screen screenshot use different coordinate frames: the same Studio window was 1160 px wide in the per-app frame and about 640 px wide in the full-screen frame. Never reuse a coordinate across the two. After switching, take a full-screen screenshot, zoom on the window region, and convert from the zoom image (zoom pixel / zoom scale + region origin) before clicking; zoom again after each click to confirm what was hit. |

## 8. Lessons from long jobs (Windows and Mac)

Collected from real multi-hour edits and cloud-export runs. They complement sections 2-7; the symptom-to-fix table is in `troubleshooting.md`.

### Choosing the route

- **Studio-only edit**: fine for flat clips and for a 360 clip cut into a short flat piece. Studio can finish the whole timeline (FlowState, keyframe reframing, built-in transitions and effects, captions) and export 1080p flat locally (about 5-7 min for ~100 s on a mid-range GPU; about a minute on Apple silicon).
- **Studio as the stitcher only**: when you need a second audio lane, ducking music under speech, loudness control, graded or lettered output, or when the Mac may lock, let Studio do the 360 part only (2:1 project, FlowState, 8K panorama export), then align each export to the source clip by audio cross-correlation and reframe locally with ffmpeg `v360` (`ffmpeg_pitfalls.md`, `x6_capture_notes.md`). Reasons seen in practice: one audio lane that cannot overlap, built-in music licensed for non-commercial use only, and per-app tools losing the Studio window whenever the screen locked mid-edit.
- Keep the **per-shot reframe parameters** (yaw, pitch, fov) in a JSON file whichever route you use. Without them the shot cannot be re-framed from the 8K panorama later (super-resolution, resolution change).

### Head/tail loss and time alignment

- A 29.97p 360 clip longer than about 10 s lost about 2.98 s at the head and about 3 s at the tail in the export; a 4.2 s clip and 50p clips kept their full length, but an 8.1 s 29.97p clip showed only 5.1 s on the timeline (3 s shorter, all of it at the tail), so do not assume a short clip is safe: compare the timeline length with ffprobe. In "Multiple Clips" exports the `-clipN` numbering follows the timeline order.
- Measure the head offset from the **audio** (cross-correlate the exported file against the source's audio), not from timeline read-backs: cut points in the export drifted from the timeline by up to -0.35 s over 20 cuts. Gate any speech shot on an alignment error of at most 40 ms before delivering.
- A freshly measured export is also the way to find cut times for later steps (`select='gt(scene,0.2)',showinfo` with `-hide_banner`).

### Camera-movement templates and Deep Track need clean view data

- A template or Deep Track is refused ("cannot add camera movement here") on flat clips and on 360 clips that carry in-camera reframe data (the Viewfinder panel then shows **Delete View Data** and no Deep Track button; a 5.7K clip can carry it). Press Delete View Data (this resets to the default view), then apply the template. After a template is applied the pan/FOV/distortion values are rewritten (one test: pan 180, FOV 128.7, distortion 0.50) and Delete Movement appears.
- Deep Track: select the clip, put the playhead where tracking should start, press Deep Track; the view dims, auto-detected targets get green markers; drag-select one or click a marker. It runs to the end of the clip by itself (a 12 s clip took about 18 s), leaves a green bar on the clip, and the pan follows the target. Mac check: the hint under the preview reads "drag to select the target, or click an auto-detected target"; no markers showed on that frame, so a drag-select was used, which brings up a Start Deep Track button that must be pressed. A 5 s clip finished in under 5 s; the panel then shows Deep Track and Reset View Data, and the export kept the target near the horizontal centre (small view change; tracking through a large turn not tested; `camera_moves.md`).

### Cloud media (Insta360+), only when the user is signed in

- Sign-in is the user's own action; never enter credentials. The cloud list view shows only name and creation date (no size).
- Right-click on a cloud item: Open / Share / Download / Favorite / Rename / Add to album / Select all, and **Delete from Insta360+ account as the last entry - never click it**.
- Download dialog: file name, destination with a Browse button, an "set as default download path" checkbox (leave it unticked; the chosen folder is still reused for the rest of that run). Browse opens a system folder picker where typing is refused: double-click down to the folder, then Select Folder. A video downloads as a "<name>-original" folder (360: insv + LRV; flat: mp4 + LRV); a photo as a single file.
- Cloud export (the route used when local 8K export was too slow): cloud media library, pick clips, Export, panorama video, source resolution, recommended bitrate (8K H.265 about 60 Mbps, roughly a third of the original size), FlowState. **At most 10 jobs in the queue**; extra jobs are dropped with an "exceeds the task limit" notice, so top the queue up as jobs finish. Short clips took 2-5 minutes each with 10 in parallel; downloads ran about 3 MB/s; output file names get a `_HHMMSS` suffix. The cloud editing panel has no stitching option. Use list view sorted by file name; scrolling one notch moves an unpredictable number of rows, so screenshot and read the names before selecting.
- "Copy properties" then "Paste properties" (right-click) applies the same stabilization and stitching settings to many clips at once; tick only the groups you want.
- AI Director output is made on the phone (card back in the camera, app connected, album, AI Director) and never reaches the cloud; desktop Studio has no AI Director or one-tap auto edit. Moments (cloud auto-highlights) also appears only in the phone app.
- Studio's home and cloud screens can show the account name or avatar; keep such screenshots out of anything that will be shared.

### Window focus, remote sessions and clicks that silently fail

- On Windows, Studio exposes no controls to UI Automation (a single Window node), so everything is screenshot + coordinates. A remote-desktop window in the foreground blocks input from normal processes (UIPI) with no error; another app that grabbed the foreground (for example a cloud-sync notification) swallows clicks too. Before each click round confirm that Studio is not minimized, is the foreground window and is the window under the cursor; if not, bring it back (`open_application` for the per-app tools, or minimize and restore) instead of clicking.
- After the user declines computer-use access once, later requests in the same conversation are auto-denied without a prompt: start a fresh session. Never switch to raw input-injection scripts to get around a denial.
- Studio steals the mouse while it works; ask before starting a long click session.

### Misc spot facts

- The speed bar above a clip: clicking its label opens the speed menu; dragging an end bracket **stretches the clip and changes its speed** (it became 0.9x) rather than selecting a sub-range. Build ramps by splitting first.
- Music added with "+" lands after the last audio item and can lengthen the project (1:11 became 2:18 in one test); a second audio item dropped on an occupied spot is refused ("not enough room on the track").
- Reframe "Distortion" 0.95 bends the view like a little planet; 0.4 looked natural (spot values on one 360 clip). The Tiny Planet preset sets FOV 155 and distortion 1.00 but leaves pitch alone: pitch +90 gives a tunnel-like picture, -90 a downward one. There is no separate Crystal Ball button.
- Flat clips have no stabilization; the Imaging tab's Auto Horizon Leveling crops. FlowState exists only for 360 clips, and turning it off also turns off stitching optimization.
- An effect or music dropped past the last video clip lengthens the project; split at the old end and delete the tail.
- Autosave: "auto-saved locally" beside the project name; the marked area is saved with the project.
- Studio's exporter keeps a stuck export's percentage at 0% while the file may still grow; judge by file size (section 5). After a forced restart the exporter may briefly spawn another exporter process that ends by itself: confirm both are gone before reopening.
