# Insta360 Studio UI map

Where things are in Studio 6.0.x. Labels are given in English; the user's UI may be in another language, so translate with `scripts/studio_labels.py --find "<English label>" --to <ui_lang>` (Studio ships its strings as `translations/<lang>.json`). Layout positions are from the Windows build; macOS uses the same layout with the app menu in the top bar.

## Modes (renamed in 6.0.4)

| Mode | Old name | How to get there | Use it for |
|---|---|---|---|
| Home | - | App start | Media cards, albums, project library, Auto Edit, and two ways into a new project: **Create a Video** (zh-CN 开始创作, zh-TW 開始創作; string key `startup_home.video_edit`) and **New project** (zh-CN 创建新项目). Insta360's 6.0.4 release notes call the first one "Start Creating"; that wording is not in the string files, so `studio_labels.py --find "Start Creating"` returns no match - search "Create a Video" or "New project". |
| **Media editing mode** | Media page | Double-click a media card | One clip at a time: stitching, stabilization, color, reframe keyframes, Deep Track, TimeShift, single-clip export. Saves `.insprj`. |
| **Project editing mode** | Project page | "Create a Video" / "New project" on Home, or open a project from the library | Multi-clip timeline with music, text, stickers, transitions, effects, filters, Movement templates, multi-clip export. Saves `.insproj`. |

Older docs, videos and forum posts use "Media page" and "Project page"; accept both.

## Project editing mode layout

| Area | Contents |
|---|---|
| Top left: resource tabs | Media (Project Media / General Media / Temporary Media / Cloud Media), **Music**, **Text**, **Sticker**, **Transitions**, **Effects**, **Filters**, **Template**, **Movement**. Each tab opens its library; items download on demand. Spot-tested on 6.0.8: the visible row was Media, Music, Text, Sticker, Effects, Transitions, Movement plus a ">" overflow button; Filters is shown directly only when the left panel is wide enough (otherwise under ">"). Observed in a **2:1 (360 Panorama) project**: the tab row shows Filters (滤镜) where Movement (运镜) was, because Movement templates do not work there, and the Transitions library has no Panorama group (`transitions.md`). Left-hand category lists are **filters**, not scroll anchors; "My Favorites" and "My Downloads" sit below them. In the Media tab, "Media Library" holds Local Media (each camera "-original" folder is one entry; its LRV is not listed separately), Camera Media and Cloud Media. |
| Centre: preview | Player with preview-mode switch (Flat / 360 / Hybrid) and quality (Ultra HD / HD / Smooth). Keyframes and Deep Track do not work in 360 preview mode. |
| Top right: detail panel | Changes with the selection: clip (reframe/viewfinder, keyframe transition curve, stabilization, color "Adjust", speed), audio (volume, fade in/out, denoise), text (size, position, rotation, opacity, color), transition (transform, reset). |
| Top right: Export + Task Center | Export button; the Task Center icon shows queued/background exports with a counter. |
| Right panel tabs by selection (spot-tested) | 360 video: Viewfinder, Stabilize, Stitch, Imaging, Audio, Watermark, Stats. insp photo: same without Audio and Stats. Flat mp4: Imaging, Audio, Watermark, Stats (**no** viewfinder, so no reframe). jpg: Imaging, Watermark. Nothing selected: Project Info (name, folder, ratio, frame rate, Modify). A filter is edited at the top of the **Imaging** tab. |
| Bottom: timeline | Main video track, audio/music lane, text and sticker tracks (several allowed since 6.0.6), effect tracks. Tools: Split, Trim beginning / Trim end, Main Track Magnet, Auto Snapping, Preview Axis (yellow line that follows the mouse, **not** the playhead), track lock/mute, zoom slider, In/Out marks, Guides. Spot-tested: an effect creates its own effect track above the main track, a text segment creates a text track at the very top, a **filter creates no track** (it attaches to the clip and shows as a tag before the clip name). Toolbar: undo, redo, split/trim buttons, delete, speed (lightning icon), Keyframe, Track. Bottom toolbar of a selected 360 clip includes Deep Track. |
| Project creation | Ratio: 16:9, 9:16, 1:1, 4:3, 3:4, 2.35:1, **2:1 (360 Panorama)** (the 2:1 option exists only here; the player's ratio menu does not offer it later). Frame rate: Auto, 24, 25, 30, 50, 60. Choose before adding clips. Studio autosaves ("auto-saved locally" shows beside the project name). |

## Media editing mode (single clip)

| Feature | Label to look up | Notes |
|---|---|---|
| Reframe | Viewfinder; Pan / Tilt / Roll Angle; FOV Control; Distortion Control; Reorient | Mouse wheel = FOV in custom view. Right-click the preview to add a keyframe. |
| View presets | Strings name: Tiny Planet, Crystal Ball, Natural View, Default (Fisheye), Ultra Wide+ (Action), MaxView, MegaView, Linear | Spot-tested in project editing mode (6.0.8): a 360 video shows **5** icons (Tiny Planet, then MEGA, ULTRA, DEWARP, LINEAR), an insp photo 4 (no LINEAR), and there is **no Crystal Ball button**. Media editing mode was not re-checked. |
| Keyframe curve | Keyframe Transition: None, Smooth Dissolve, Fade-In Fade-Out, Slip-In Slip-Out, Fade-In Slip-Out, Slip-In Fade-Out | Playhead between two keyframes. Six icons without tooltips; order and behaviour in `camera_moves.md`. |
| Stabilization | FlowState (Standard / Advanced), Horizon Lock (360 / 45 deg), Lock Direction | Turning FlowState off also turns off sphere stitching optimization. |
| Tracking | Deep Track: Start / Stop / Continue tracking / Fast Tracking | Only FOV and distance editable inside a tracked zone. |
| Speed | TimeShift, Speed, Custom speed, Motion Blur, Motion ND, Frame Interpolation (Normal / Optical Flow), Speed Editor | One decimal; overlapping segments refused. |
| Color | Adjust: Exposure, Brilliance, Highlights, Shadow, Contrast, Brightness, Black Point, Saturation, Vibrance, Temp, Tint, Definition; Color Plus, Clarity Plus, LUT, Anti-Flicker, Remove purple fringing, Remove Grain | |
| Audio | Wind Reduction, Noise Reduction, Voice Focus, Direction Focus (export only), Ambisonic 360 audio, Volume, Fade in/out, Mute, Separate / Restore Audio | |
| Watermark | brand logo or time watermark; flat (screen-fixed) or 360 | Check before export if the user does not want a logo. |

## Shortcuts

Official shortcut tables do not exist. Known from the app's own strings and live use (Windows; Mac = Cmd for Ctrl, unverified):

| Action | Windows | Source |
|---|---|---|
| Export | Ctrl+E | app strings |
| File properties | Ctrl+I | app strings |
| Open in folder | Ctrl+Alt+O | app strings |
| Multiview | Ctrl+Shift+M | app strings |
| Quit | Ctrl+Q | app strings |
| Split at the **hover preview line (mouse position)**, not the playhead | Ctrl+B | live use, spot-tested on 6.0.8 |
| Undo | Ctrl+Z | documented for Mac (Cmd+Z); redo binding: read the tooltip |
| Play / pause | Space | user forum |
| Step 1 frame / 10 frames | Arrow / Shift+Arrow (media player) | live use |
| Timeline zoom | Ctrl+= / Ctrl+- | user forum |
| Trim end | W | live use (tooltip "Trim end (W)") |

Studio has about 30 more bindable actions (keyframe, snap, guides, mark in/out, screenshot, full screen...). If you need one, hover its button and read the tooltip instead of guessing.

## Other entry points

| Item | Windows | macOS |
|---|---|---|
| Preferences (hardware acceleration, codecs, cache, file paths, preview quality) | Menu -> Settings -> Preferences | app menu -> Preferences |
| Check for updates | Menu -> Help | app menu |
| Auto Edit (one-tap edit) | Home | Home |
| Multiview | Ctrl+Shift+M | Cmd+Shift+M |

Do not change Preferences unless the user asked; they are global and persist across projects.

## Public release-note timeline (editing-relevant items)

From Insta360's public download-metadata notes (Mac and Windows notes are identical unless marked); 6.0.8 was installed locally but not listed publicly when checked, so it has no public notes. Dates are release dates.

| Version | Date | Editing-relevant change (paraphrased) |
|---|---|---|
| 5.0.0 | 2024-03-26 | Multi-file 360 timeline, background music, text and transitions (built-in library or own files), faster keyframing, custom Speed Editor |
| 5.1.0 | 2024-04-16 | X4 support, AI Stitching, MegaView FOV |
| 5.2.2 / 5.2.4 | 2024-07 / 08 | Adjustable project frame rate; "Adjust" colour panel |
| 5.4.6 | 2024-11-22 | Reframe after Deep Track; time watermark; right-click to add a keyframe |
| 5.4.8 | 2024-12-23 | Preset linear viewpoints for keyframes; Deep Track 2.0; preview-quality option |
| 5.6.0 / 5.6.1 | 2025-04 | X5; space-bar quick preview; **360 VR editing and export on the Project page**; Anti-Flicker |
| 5.6.4 | 2025-06-30 | Project export runs in the background Task Center; Mac two-finger trackpad view swipe |
| 5.7.0 | 2025-07-12 | In/Out mark tool on the Project page; Mac `.zip` containing a `.pkg` installer |
| 5.7.4 | 2025-09-23 | Export several clips at once; Mac only: Apple Vision Pro APMP metadata |
| 5.8.2 | 2025-11-14 | 3:4 and 4:3 ratios; Guides tool; adjust 360 perspective without keyframes |
| 5.8.8 | 2026-01-09 | **Movement** (camera-movement templates) on the Project page |
| 5.9.4 | 2026-04-15 | Cloud integration on the Project page; Mac requires macOS 13+ |
| 5.9.8 | 2026-05-29 | Copy/paste project attributes; music import and extract audio from video |
| 6.0.2 | 2026-08-12 | X6 support; Home redesign; Filters on the Project page |
| 6.0.4 | 2026-09-04 | Flat (screen-fixed) watermark; **mode renaming** (media editing / project editing / Start Creating); Batch Settings became right-click copy/paste attributes |
| 6.0.5 | 2026-09-14 | View adjustment auto-applies to the current clip unless it already has keyframes or view edits; export queue restored |
| 6.0.6 / 6.0.7 | 2026-09-30 / 10-20 | Stickers; multiple text and sticker tracks; 360 snapshot at original resolution |

Other facts: the Windows build is Qt/QML (accessibility tree nearly empty); the Mac build exposes buttons, fields and dropdowns. Official hardware requirements: Windows 10/11 with a GPU above GTX 1660 and 16 GB RAM (ARM Windows from 6.0.0; Windows 7 dropped in 5.7.2); macOS 13+ with Apple M1 or newer. Official shortcut tables do not exist; Ctrl+= / Ctrl+- (timeline zoom), Space and arrow keys come from a user forum. Preview quality: Windows "low-resolution proxy", Mac 480p/720p; turn off Ultra HD preview on weak machines; on a laptop with two GPUs make sure the discrete GPU is used (Mac: turn off automatic graphics switching).
