# Troubleshooting and hard limits

## Studio limits to plan around

| Limit | Workaround |
|---|---|
| Keyframes and Deep Track cannot share a span; Deep Track zones cannot take pasted keyframes; spans with existing reframe/camera-path data cannot take Deep Track | Split the clip; keyframe one part, track the other. |
| Panoramic transitions only between two adjacent 360 clips with >0.2 s continuous clip at the joint; no tracking or reframe-drag inside the transition; transitions cannot be copied | Use flat-friendly transitions (flash, fade) for flat clips; leave handles at joints. |
| Camera-movement templates only on 360 clips, not in a 2:1 project, and not on a clip that already has keyframes or Deep Track; also refused ("cannot add camera movement here") on a 360 clip that carries in-camera reframe data | Apply the template to a split-off span; press Delete View Data first if that button is shown. |
| Panorama-group transitions only between two consecutive 360 clips (refused at a flat-to-360 joint) | Use a Basic-group transition at mixed joints. |
| 360 (equirectangular) export happens only in a 2:1 project, where it is automatic (no type switch); flat projects cannot export 360 | Create a separate 2:1 project for the 360 deliverable. |
| 8K panorama export stuck at 0% (observed on a 6 GB-VRAM laptop GPU, twice; cause unproven) | Restart the exporter as in the stuck-export row below, then export at 4K. |
| Keyframes need an original 360 recording and a non-2:1 project; a 360 (equirect) export ignores them | Make the 360 deliverable in its own 2:1 project; reframe only in flat projects. |
| Wide-angle MP4 (Ace/GO) cannot be reframed | Treat as flat footage. |
| Motion Blur only at >= 2x, export-only | Accept no blur on 1x whips and sell the move with a whoosh. |
| Speed is constant per segment (1 decimal); overlapping changes are refused | Build ramps from several short segments. |
| Optical-flow interpolation only with slow motion, export-only | Mark-area test export first. |
| One audio lane: SFX cannot be layered over music | `scripts/post_audio.py` after export. |
| No reverse, no freeze frame | `scripts/post_fx.py` after export. |
| 360 preview mode does not support keyframes or Deep Track | Switch preview to flat/hybrid while editing. |
| Multiple-Clips export drops text and audio | Use Single Clip for finished edits. |
| Libraries (transitions, effects, templates, music, SFX) download on demand | Needs network; download only what you use. |
| 29.97p 360 clips longer than about 10 s lose roughly 2.98 s at the head and again at the tail in the Studio export (a 4.2 s clip and 50p clips kept their full length); timeline read-back differs from the real export by up to -0.35 s | Locate the real head offset from the audio (cross-correlation against the source) before using source times; re-detect cut times from the exported file. |
| "Multiple Clips" export names files `<name>-clipN` in **timeline order**, not the order the clips were added | Match each output to its source by length or audio. |
| One Studio audio lane only; Studio's built-in music and SFX are licensed for personal non-commercial use (user service agreement 4.5) | Keep music and mixing outside Studio when the video is monetized (`audio_sfx_music.md`, `post_ffmpeg.md`). |
| Cloud right-click menu in Studio ends with "Delete from Insta360+ account" | Never click it; it deletes the cloud copy of the file. |
| Cloud batch export accepts at most 10 jobs at once; extra jobs are dropped with an "exceeds the task limit" notice | Top the queue up as jobs finish; 360 cloud export needs the Premium plan. |
| Some features (AI Director style auto-edits, Shot Lab effects) exist only in the phone app | Say so; do not imitate with risky hacks. |

## Symptoms

| Symptom | Cause | Fix |
|---|---|---|
| Click or drag did nothing | First interaction after selecting a list row is swallowed; or a one-shot drag on effects/SFX | Click once to focus, retry; use segmented drags. |
| Typing "-" zoomed the timeline / Ctrl+A selected all clips | The value field was not in edit mode | Click into the field, confirm caret, retype; read back. |
| Value reverted | First edit after moving the playhead | Re-enter and read back. |
| Curve control greyed out | Playhead not between two keyframes | Move playhead between them. |
| Text change not applied | Needs Tab | Press Tab after typing. |
| Audio fade / reframe number not applied | Tab does not commit these fields | Press Enter; reframe numbers also need a double-click to enter edit mode. |
| Pasted text got appended to the old text | Triple-click does not select all | Click the box, End, Shift+Home, paste, Tab. |
| Split landed at the wrong time | Ctrl+B cuts at the mouse hover line, not the playhead | Park the mouse on the clip at the intended time first. |
| Export dialog shows an old or unrelated folder | Studio remembers the last export folder across projects | Check the folder before every export. |
| Import dialog opens in an old or unrelated folder | Studio also remembers the last import folder across projects and sessions | Paste the full folder path into the File name field and press Enter before picking files. |
| Two media-library items share a name | The library keeps media imported by earlier projects | Click the item and read Media Info -> File Path (zh-CN 媒体详情 -> 保存路径) before adding it to the timeline. |
| Export progress shows 0% for minutes | The percentage is unreliable | Compare the output file size over time. |
| Clip import failed: "no main file found for the LRV" | An LRV cannot be imported alone | Import the camera's "-original" folder or the INSV. |
| Windows: every click does nothing and no error appears | A remote-desktop window is in the foreground (high integrity); input injected from a normal process is blocked (UIPI). A cloud-sync notification or another unapproved app in front also swallows clicks | Minimize then restore Studio to take the foreground back; check that Studio is foreground before every round of clicks (and that the window under the cursor is Studio). Any click helper should exit instead of clicking when Studio is minimized or not foreground: one unguarded right-click once landed in the user's terminal, where right-click means paste |
| Mac: per-app tools cannot see Studio, or a batch stops halfway | The Mac locked (screensaver with password) | Check `ioreg -n Root -d1` for `CGSSessionScreenIsLocked`; never type the password; keeping the Mac unlocked is the user's decision |
| Camera-movement template refused ("cannot add camera movement here") | Flat clip, or a 360 clip carrying in-camera reframe data (a 5.7K clip can) | Press Delete View Data first (Deep Track also needs it), then apply the template |
| Music "+" extended the project far past the last video clip | Music is appended after the last audio item, whatever the playhead says | Trim the music, or split at the intended end and delete the tail |
| Dragging the end bracket of the speed bar changed the clip's length and speed (became 0.9x) | The bracket stretches the clip; it does not select a sub-range | For ramps, split the clip first (Ctrl+B or the Split button) and set a speed per piece |
| FlowState panorama points in a different direction than the LRV preview | FlowState equirect azimuth follows the travel direction and differs from the LRV's camera frame by 130-180 degrees, different per clip and per second | Re-detect the direction on the stabilized panorama; do not reuse LRV angles |
| Effect made the film longer | Effect dropped past the end | Split at old end, delete tail, shorten the effect. |
| Preview shows the old frame | Preview not refreshed | Verify on an exported test clip. |
| Screenshot is black | Capture race | Wait ~3 s, capture again. |
| Export stuck at the same % for >5 min, file not growing | Exporter service hang | Close project, quit Studio; end only `studio-exporter-service` if Studio hangs; reopen and export once. |
| Overwrite prompt ignores the first click | UI quirk | Click again. |
| Typed file name lost letters | Input method editor active | Paste the name from the clipboard. |
| "No capable devices" from NVENC on re-encode | 10-bit source into `h264_nvenc` | Add `format=yuv420p` or use HEVC 10-bit. |
| 360 file plays as a flat stretched image | Metadata lost after ffmpeg | `scripts/spatial_meta.py inject`. |
| Computer-use access denied | Dialog was declined or appeared on a screen nobody watched | Ask the user to approve on the computer; repeated requests in the same conversation may be auto-denied, so a fresh session may be needed. Never bypass with other input tools. |
| Labels in the docs do not match the screen | Studio 6.0.4 renamed the modes: *Media* -> "media editing mode", *Project* -> "project editing mode", new "Start Creating" entry (shown in the app as "Create a Video" / 开始创作; "Start Creating" itself is not in the string files); Batch Settings became right-click copy/paste attributes | Look labels up with `studio_labels.py --find`; accept both old and new names. |
| Black or green preview, "Cannot allocate memory" on export | GPU decode/encode path | Preferences: turn off CUDA and hardware decoder/encoder, retry. |
| Choppy playback | Preview quality too high for the machine | Lower preview quality (Windows: low-resolution proxy; Mac: 480p/720p), turn off Ultra HD preview, make sure the discrete GPU is used. |
| Import fails | Files renamed or separated (INSV + LRV, `_00_` + `_01_`), emoji/symbols in the path, or Studio older than the camera | Restore original names and folder; update Studio (only with the user's OK). |
| UI layout broken | Corrupt config | Ask the user before resetting; resetting deletes the config folder (see below) and their preferences. |
| A transition or effect is missing, greyed out or will not drop in this project | The item does not support the project ratio (packages list their ratios; some only 16:9 / 9:16), or its download is incomplete | Pick another item or test in a 16:9 project. On Windows, downloaded packages are cached under the roaming-profile Studio data folder (`Meishe\Insta360 Studio\.effectsdk\assetpackage\`) (Studio's editing engine); do not delete anything there without the user's OK. |

## Windows vs macOS

| Item | Windows (spot-tested on 6.0.8) | macOS (spot-tested on 6.0.8, Apple silicon, one macOS desktop, 2026-11-28/29; rows without a note below come from documentation only) |
|---|---|---|
| Supported OS / hardware | Windows 10/11, GPU above GTX 1660, 16 GB RAM; ARM Windows from 6.0.0 | macOS 13+, Apple M1 or newer, 16 GB RAM. Recent builds are reported as Universal, but Intel Macs are not officially supported. |
| Modifier | Ctrl | Cmd |
| Split | Ctrl+B (cuts at the hover preview line under the mouse, not at the playhead) | **Cmd+B did nothing** in the Mac sessions; use the toolbar Split button (its tooltip shows the shortcut). Where the Mac button cuts (pointer or playhead) was not checked. Trim beginning (Q) and Trim end (W) buttons work and ripple later clips left |
| Export | Ctrl+E | Cmd+E not tried; click the Export button |
| Multiview | Ctrl+Shift+M | Cmd+Shift+M (from the app's own strings; not tried) |
| Undo | Ctrl+Z | Cmd+Z is documented by Insta360 but **did nothing** in the Mac session; use the toolbar Undo button |
| Play/pause, step, timeline zoom | Space, arrow keys, Ctrl+= / Ctrl+- | Space, Cmd+= / Cmd+- (not tried). In background (per-app) control, arrow keys did not move the playhead: click the ruler and read the timecode back instead. Use the timeline zoom -/+ buttons |
| Preferences | Menu -> Settings -> Preferences | "Insta360 Studio" app menu -> Preferences |
| Check for updates | Menu -> Help | "Insta360 Studio" app menu |
| App location | Found via the Uninstall registry entry; `translations/` next to the exe | `.pkg` install, bundle id `com.insta360.studio`; usually `/Applications/Insta360 Studio.app` (locate with `mdfind "kMDItemCFBundleIdentifier == com.insta360.studio"`); location of `translations/` inside the bundle to be confirmed |
| Config / cache | the local application-data folder, `Insta360\Insta360 Studio\` (`cache\` inside) | `~/Library/Application Support/Insta360/Insta360 Studio/` (`cache/` inside); also `~/Library/Caches/Insta360/Insta360 Studio` |
| Trackpad | - | Two-finger swipe changes the view (toggle in Preferences; documented, not tried) |
| Control exposure | Accessibility tree shows one Window node only (Qt/QML); screenshot + coordinates only | Buttons, text fields and dropdowns are exposed; background (per-app) control can click buttons and overwrite text fields. Dropdowns, the macOS open/save panels and some fields need full-screen control (see `operation_playbook.md` section 7) |
| Stabilized 2:1 panorama export | 8K stuck at 0% on a 6 GB-VRAM laptop GPU; 4K fine | Worked: 2:1 project, FlowState on by default, 8K 30 fps H.265 186 Mbps, about 2 min of footage in about 3.5 min |
| Mac-only export features | - | Dolby Vision (Apple silicon), Apple Vision Pro APMP metadata |

These folders hold account data: do not open or copy files from them. `scripts/av8d_env.py` resolves the app location and reads only the version and UI-language lines it needs, and reports what it tried. Keyboard shortcuts are not documented officially. On the Mac the Ctrl -> Cmd assumption failed for Split and Undo (toolbar buttons work); the other Mac shortcuts above are untested. Not yet verified on the Mac: Preferences paths, Dolby Vision / APMP export options, `scripts/av8d_env.py` and the post scripts (CI configured, not yet run), and a formal fresh-session acceptance run.
