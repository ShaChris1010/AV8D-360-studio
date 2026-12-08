# Platform matrix

Status of each part of the skill per platform. "Verified" means an agent actually did it on that platform; "spot-tested" means one live trial per item - enough to confirm or correct the wording, not a coverage claim; "documented" means written from Insta360's documentation and the app's own string files without a live run. Windows trials: Studio 6.0.8, Windows 11, Insta360 X6 footage, non-English UI, one laptop with a 6 GB GPU. Mac trials: Studio 6.0.8, macOS on Apple silicon (one desktop), non-English UI, X6 footage, sessions of 2026-11-28/29.

| Area | Windows 11 | macOS (Apple silicon) |
|---|---|---|
| Studio version checked | 6.0.8 | 6.0.8 |
| `av8d_env.py` finds Studio, version, UI language, translations | verified | documented, not yet run on the Mac (expects `/Applications/Insta360 Studio*.app` or `~/Applications`; the `translations/` location inside the bundle is unconfirmed) |
| `studio_labels.py` | verified | CI configured, not yet run |
| `probe_media.py`, `qa_sheet.py`, `spatial_meta.py`, `post_audio.py`, `post_fx.py` | verified (pytest) | CI configured, not yet run |
| Operation playbook (clicks, drags, field edits) | spot-tested on live edits (6.0.8); several earlier statements corrected | spot-tested: a 21-clip flat project cut with per-app (background) control plus full-screen control for dropdowns and open/save panels; **Cmd+B (Split) and Cmd+Z (Undo) did nothing - toolbar buttons work**; reframe number fields, trims, transitions, export all done; details in `operation_playbook.md` section 7 |
| Import insv / insp / LRV / MP4 | spot-tested: insv (8K, 5.7K), insp, flat mp4 (landscape, portrait), jpg import; an LRV alone fails to import | spot-tested: whole-folder import, split recording (two consecutive insv) became one item, symlinks work, SD card listed as a media source; the multi-select inside a folder did not work |
| Transitions, effects, filters, stickers, text | spot-tested one item each: Panorama > Tiny Planet, Basic > Glow Sweep, Dynamic > Flash, B&W > B&W-1, Default text and one text template. Library catalogues listed (names only); stickers listed, not applied | spot-tested: dragging transitions from the library, transition duration slider (a 0.8 s dip-to-black showed its dark part for about 0.5 s); library names read in zh-TW; effects, filters, stickers and text templates not re-tried |
| Camera-movement templates, keyframe curves, speed, Motion Blur | spot-tested: Forward Orbit template, all 6 keyframe curve icons sampled, segmented speed, 2x Motion ND, 0.5x optical flow, Deep Track on an X6 8K clip, Tiny Planet view. Not measured: audio fade curve, whether Deep Track keeps the target centred, exact Flash length | spot-tested: keyframes on a 360 clip (multi-turn angles shown as turns; numeric-difference interpolation), keyframe curve icons show tooltips (fifth = ease-in-out), Auto Horizon Leveling on flat clips. No record of Deep Track, camera-movement templates or speed ramps being tried on the Mac; open checks: whether a step-like hold curve works, keyframe interpolation across a transition, over-the-top flip path, cutting between two keyframes |
| Export flat 16:9 / 9:16 / 1:1 | spot-tested: 720p marked-range exports in all three ratios | spot-tested: 1080p30 H.265 10-bit, 106 s in about a minute (bitrate slider up to 200 Mbps, no watermark by default); the file-name field did not accept typing in background mode; 16:9 only |
| Export 360 equirectangular with spherical metadata | spot-tested: 4K (4320x2160, H.265 10-bit) export needs its own 2:1 project; v1 + v2 metadata measured on the file; 8K stalled at 0% twice on a 6 GB-VRAM laptop (cause unproven), 5.7K untested | spot-tested: 2:1 project, FlowState on by default, "Multiple clips" export (`-clipN` in timeline order), 8K 30 fps H.265 186 Mbps, about 2 min of footage in about 3.5 min; no record of the metadata being re-measured on the Mac; 5.7K untested; Mac-only APMP / Dolby Vision options not tested |
| End-to-end acceptance run in a clean folder | done once (2026-11-09, Studio 6.0.8, Chinese UI): a fresh agent session with only this plugin produced a 19 s cut from one 360 clip and one flat clip - keyframed Tiny Planet move, Flash effect, Glow Sweep transition - exported 16:9 (1920x1080), 9:16 (1080x1920) and 360 (4320x2160, v1 + v2 metadata), then layered one sound effect with `post_audio.py` (-14.2 LUFS, metadata kept). Checked from files only (probe, contact sheets, loudness, metadata); not watched in a 360 player and not listened to. 8K not attempted. | **not done as a formal fresh-session acceptance.** What exists is real project work on the Mac (a 21-clip flat edit, a stabilized 2:1 panorama export) that produced the spot results above. The bundled scripts have not been run on the Mac yet (CI configured). Publication stays gated on a clean Mac acceptance run |

## Known platform differences

| Item | Windows | macOS |
|---|---|---|
| Requirements | Windows 10/11; GPU above GTX 1660; ARM from 6.0.0 | macOS 13+; Apple M1 or newer (Intel unsupported) |
| Preferences / updates | Menu -> Settings / Help | app menu |
| HDR export | Rec.2100 HLG (H.265) | adds Dolby Vision (Apple silicon) |
| Vision Pro APMP metadata | no | yes |
| Trackpad view swipe | - | yes |

macOS items marked spot-tested were observed once on one machine; the rest stay documented. macOS will be marked verified only after a clean fresh-session run on Mac hardware (including the scripts and an 8K panorama export).
