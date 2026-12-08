# Formats: what comes in, what goes out

## Input footage

Run `scripts/probe_media.py <files> --json` first. Categories:

| Category | What it is | In Studio |
|---|---|---|
| `insv_dual_fisheye` | Insta360 360 video: two square fisheye streams (e.g. 3840x3840 each, HEVC 10-bit on X-series 8K) or one 2:1 dual-fisheye stream on older models | Native. Stitching, FlowState and gyro data are applied by Studio. Large 5.7K+ recordings may be split across two files; both must be present. |
| `lrv_proxy` | Low-res proxy recorded next to each insv (unstitched dual fisheye, e.g. 2048x1024) | Used for preview/scrubbing. Fails to import without its main file. Handy for quick content checks outside Studio: `ffmpeg ... -vf v360=input=dfisheye:ih_fov=190:iv_fov=190` gives a rough stitch (visible seams, no stabilization). |
| `insp_photo` | Insta360 360 photo | Native. |
| `flat_video` | Normal MP4/MOV (single-lens mode, phone, other cameras) | Importable as flat footage; no 360 reframing, no panoramic transitions, no camera-movement templates. |
| `equirect_360_tagged` / `_untagged` | Already-stitched 2:1 equirectangular | Importability depends on the Studio build; reframing works only if Studio recognizes it as 360. Prefer the original insv when available. |
| `photo`, `audio` | JPG/PNG/DNG; MP3/WAV | Photos as timeline stills; audio as music (MP3, WAV). Audio can also be extracted from MP4/MOV/INSV/LRV/PRX up to 15 min. |

Official import rules (Insta360 Studio manual): JPG, MP4, MOV, INSV, LRV, INSP open in both media editing and project editing mode; DNG only in media editing mode; MP3/WAV only as music in project editing mode; TIFF not supported. Drag-and-drop works, no limit on count. Keep camera files **in the same folder with their original names**: the INSV master and its LRV, and both lens files `_00_` / `_01_` of older dual-file recordings, must sit together; renamed files or paths containing emoji or unusual symbols fail to import. "Not supported in current version" means Studio is older than the camera. Wide-angle MP4 from Ace/GO cameras cannot be reframed. Third-party (non-Insta360) equirectangular MP4: not covered by the manual; treat reframing/keyframes on it as unverified and test first.

Spot-tested import on Studio 6.0.8 (X6 footage; see `docs/PLATFORM_MATRIX.md`): insv (8K and 5.7K), insp, flat mp4 (landscape and portrait) and jpg all reached the timeline. Photos (insp, jpg) default to 15 s. A portrait mp4 in a 16:9 project is scaled up to fill the width (top and bottom cropped); a square jpg in a 9:16 export is letterboxed. An LRV imported **alone** fails (about one second of "no main file found for the LRV" toast) although the file picker accepts it. A 5.7K clip can carry in-camera reframe data, which blocks Movement templates and Deep Track until Delete View Data is pressed (`camera_moves.md`).

Things to notice in the probe:
- **10-bit + HLG** (`color_transfer = arib-std-b67`): keep HDR through the chain or convert deliberately; NVIDIA `h264_nvenc` cannot encode 10-bit, so add `format=yuv420p` if you re-encode to 8-bit H.264.
- **Timezone**: Insta360 video timestamps are typically UTC while photo EXIF is local time; correct before sorting by time.
- **No audio stream** on some clips: map audio optionally (`-map 0:a?`).
- Other footage types Studio knows: Bullet Time, Burst, Interval, Starlapse, Timelapse, HDR, AEB, PureShot, Night Shot, Single Lens, VR180, Dashcam, FPV, Wide Angle, Live Photo, Image Sequence. Bullet Time cannot be exported as reframed flat video.

## Export decisions

| Deliverable | Studio export type | Typical settings | Notes |
|---|---|---|---|
| Horizontal film | Video, project ratio 16:9 | 1080p or 4K, H.264/H.265, 25-60 Mbps, match project fps | Reframing baked in. |
| Vertical short | Video, project ratio 9:16 | 1080x1920 | Either switch the same project to 9:16 (spot-tested: export width/height swap; re-check reframes and text placement) or open a separate 9:16 project when the vertical cut needs its own framing; captions inside safe zone. Observed: after switching to 9:16 a landscape flat clip is letterboxed (fit, not cropped), and flat clips have no reframe panel to fix it. |
| Square | Video, 1:1 | 1080x1080 | |
| 360 / VR | 360 equirectangular - **automatic in a 2:1 project, there is no type switch** | source resolution (e.g. 7680x3840 for 8K), H.265 | Project editing: create the project with ratio **2:1 (360 Panorama)** (Studio >= 5.6.1) - spot-tested: a 16:9 (or any flat) project offers no 360 export type and its ratio menu has no 2:1, so a 360 deliverable always needs its own 2:1 project. Observed in the 2:1 project's export dialog: no "Video / 360 Video" choice to make; the preset dropdown carries a globe icon and the export is always panoramic. A flat clip placed in a 2:1 project is letterboxed onto the equirectangular frame (a stretched flat picture in a headset): keep flat footage out of 360 deliverables. Set the forward heading with **Reorient**, preview with **360 Monitor**, then pick a platform **Preset** at export (Match Source Resolution is the default; also Custom, Bilibili / TikTok / Apple Vision Pro / Pico / Meta Quest panorama presets). Resolutions: 4K 4320x2160, 5.7K 5760x2880, 8K 7680x3840, Custom; defaults H.265, Rec.709 10-bit, recommended bitrate follows resolution (179 Mbps at 8K, 50 at 4K). Keyframes do not apply. Separate project from the flat cuts. **8K caution:** observed on one 6 GB-VRAM laptop GPU, 8K stuck at 0% twice and 4K of the same range finished in seconds; cause not proven, 5.7K not tried (see `operation_playbook.md`). |
| Quick check | Mark area + 1280x720 | Resolution list has no 720P: choose **Custom** and type width x height | Use for anything only visible after export. |

Flat export dialog (spot-tested): range = Mark area / Full timeline; mode = Single Clip / Multiple Clips; resolution 1080P / 2K / 4K / Custom (**no 720P**); frame rate from "match project" plus 24-59.94; bitrate recommended or custom; codec H.264, H.265, ProRes 422, ProRes 422 LT; color space Rec.709 8-bit or 10-bit; optional bottom-stitching optimization. 16:9, 9:16 and 1:1 exports at 1280x720 / 720x1280 / 720x720 (Custom size, Mark area) all succeeded; changing the project ratio swaps the width/height in the dialog.

Constraints: width/height divisible by 2; ProRes width divisible by 16 and not available for cloud export; HDR only at <= 4K; exporting above source bitrate triggers a warning; high-precision stitching (AI stitching) and de-flicker / purple-fringe removal slow exports a lot. Export range = Full timeline or Mark area; mode = Single Clip or Multiple Clips (batch drops text and audio). Exports run in the background **Task Center**; local exports queue without limit.

Platform differences: Windows exports HDR as Rec.2100 HLG (H.265); **Dolby Vision export is Mac-only (Apple silicon)**; writing Apple Vision Pro (APMP) metadata is Mac-only. Speed comes mainly from the GPU: Preferences -> Hardware Acceleration = Auto, all Exporter Codecs ticked, hardware decoder on. If preview turns black/green or export fails with a memory error, turn CUDA and hardware decode/encode off.

## Insta360+ cloud media (optional)

Only if the user is signed in with a cloud plan (never sign in for them). In media editing mode the **cloud icon** lists cloud media; right-click an item -> **Download** (original file, choose a local folder) or **Start Export** (cloud renders the edit). Limits: download up to 100 selected / 5 in parallel, cloud batch export up to 10; 360 cloud export needs the Premium plan; edits on cloud media stay on this computer. Uploads start only from the camera. A cloud export stuck at 0 % is usually a queue; wait a few minutes.

## 360 metadata

Insta360 does not document which spherical metadata it writes, and user reports conflict, so this project measured it. An Insta360 panoramic export (7680x3840 in the first measurement; measured again on Studio 6.0.8 with a 4320x2160, H.265 Main 10, 3 s export, `StitchingSoftware=Insta360`) carries **both** versions in the video track:
- **v1**: a `uuid` box `ffcc8263-f855-4a93-8814-587a02521fdd` with XML (`Spherical=true`, `Stitched=true`, `ProjectionType=equirectangular`, `StereoMode=mono`, `StitchingSoftware=Insta360`).
- **v2**: `st3d` + `sv3d` (`proj` / `equi`) inside the sample entry. ffprobe shows `Spherical Mapping: equirectangular`.

A flat export has no such side data (negative control). Measured with ffmpeg 8.1.1 on the 4K panorama: `ffmpeg -i in.mp4 -c copy out.mp4` drops **both** v1 and v2; adding `-strict unofficial` keeps v2 (`st3d` + `sv3d`, ffprobe still shows Spherical Mapping) but still drops v1. So any re-mux or re-encode with ffmpeg loses v1 and, by default, v2 as well. The bundled post tools re-apply both automatically; to check or fix a file manually:

```
python scripts/spatial_meta.py check final.mp4            # exit 0 = tagged, 1 = not tagged
python scripts/spatial_meta.py inject in.mp4 --out out.mp4 # writes v1 + v2
```

Always run `check` on the final file regardless of where it came from. Platforms (YouTube 360, VR players) need this metadata to show the file as 360 instead of a stretched 2:1 picture. YouTube can take up to an hour after upload before 360 playback appears; confirm with the pan control on desktop before publishing.

## Practical export notes from long jobs

- **Panorama export on Apple silicon**: a 2:1 project, FlowState on by default, 8K (7680x3840) 30 fps H.265 at 186 Mbps, about 2 min of footage took about 3.5 min locally (Apple-silicon desktop). On a 6 GB-VRAM Windows laptop the same 8K export stalled at 0%; 4K finished in seconds. The stabilized panorama is level and ready for a local reframe (`ffmpeg ... v360=input=e`).
- **Frame-rate quirk**: with project frame rate "Auto" and 50p clips added, the export dialog defaulted to "match project 50.00"; timecode counts 50 frames per second in that case (lengthening the timeline by 12 frames added 0.233 s). Do not assume 30 or 60 from the export frame rate.
- **Head/tail loss and `-clipN` names** of 29.97p long 360 clips: see `operation_playbook.md` section 8 (align each export to the source by audio cross-correlation before using source times).
- **Reframe quality ceiling**: a flat view cut from an 8K panorama has a native width of about fov x 7680 / 360 pixels (fov 100 -> ~2133 px, fov 75 -> ~1600 px); 4K output from such a view is an upscale. Keep per-shot yaw/pitch/fov in a JSON file so shots can be re-framed later (`ffmpeg_pitfalls.md` section 5.3 covers super-resolution).
- **Cloud export route** (when local 8K is too slow and the user has the plan): panorama video, source resolution, recommended bitrate, FlowState; at most 10 jobs queued; see `operation_playbook.md` section 8. ProRes is not available for cloud export; 360 cloud export needs the Premium plan.
- **Insta360 X6 file facts** (probe-verified): an `.insv` is two `hevc 3840x3840 yuv420p10le` streams (one fisheye per lens); flat mp4 is 3840x2160 or 2160x3840 HEVC 10-bit; the LRV of a 360 clip is an unstitched dual fisheye (1920x960 or 2048x1024) and the LRV of a flat clip is 1280x720; some flat clips have no LRV of their own. A flat clip carrying rotation metadata that does not match its pixels (the pixels are already upright) must be read with `-noautorotate`. X6 spec and shooting notes: `x6_capture_notes.md`.
- Re-muxing a Studio 360 export with `ffmpeg -c copy` drops spherical metadata: see the "360 metadata" section above and `ffmpeg_pitfalls.md` section 5.2.
