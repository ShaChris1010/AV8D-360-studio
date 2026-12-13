---
name: av8d-360-studio
description: Single entry point for all video work (plan, select, edit, review, deliver), driving Insta360 Studio through computer use on Windows or macOS (reframing 360 footage, keyframed camera moves, transitions, effects, text, music, exports to 16:9, 9:16, 1:1 or 360 equirectangular) plus bundled ffmpeg scripts for what Studio cannot do (layered SFX, reverse, freeze, loudness, 360 metadata). Carries house rules, editing and directing grammar, vertical-short collage, selection and review, AI-generated shots, multi-angle, travel pipeline, narrated story series and explainer storyboards. Use when the user wants to cut, reframe or export Insta360 footage (.insv, .insp, LRV, MP4), edit in Insta360 Studio, make a travel video, vlog, 360 or vertical short, a narrated folk-tale series or a tutorial storyboard, or asks for cinematic or AI-style camera moves. 中文觸發詞：旅遊影片、旅行影片、剪旅遊片、Insta360／X6 素材、換機位、多機位、直式短片、Shorts、剪影片；台灣民俗故事影片、戲說台灣、台灣故事短片／長片、講古、把民間故事做成影片、點名台灣民間故事或人物（如林投姐、虎姑婆、廖添丁、魔神仔）；操作教學影片、demo 影片腳本、解說影片分鏡、使用方法影片、用那套影片方式。
---

# AV8D-360-studio

Agent skill for all video work. You drive **Insta360 Studio** (desktop) with computer use; this skill says what Studio can do, how to operate it reliably, how to make edits look intentional and how to finish with ffmpeg when Studio cannot. If a `local/README.md` exists beside this folder's `SKILL.md`, read it first: its rules add to and override this file.

Unofficial. Not affiliated with Insta360 (Arashi Vision Inc.) or Higgsfield. Platform status: Windows spot-tested on Studio 6.0.8 (one trial per item, plus one end-to-end acceptance run). macOS used live on 2026-11-28/29 (macOS desktop, Studio 6.0.8, non-English UI): background computer use (`app_*` tools) clicks buttons, drags and edits text fields; dropdowns and the native open panel need full-screen control; a 2:1 project with FlowState and 8K 30 fps H.265 panorama export works (about 2 min of footage took 3.5 min), 1080p exports about 1 min per 106 s; Cmd+B does not split (use the toolbar button); while the screen is locked `app_*` cannot see Studio. Not yet done on macOS: formal acceptance run, Studio's built-in transitions, effects, text and music, Deep Track, 5.7K export, and the recipe-level items marked untested in the references.

## Pick the pipeline first

Paths are relative to this skill's folder. The hard rules below apply to every pipeline.

| Pipeline | When | Read |
|---|---|---|
| 360 / travel / general editing | Insta360 footage, travel video, vlog, vertical short, any cut | The Workflow below |
| Narrated story series | A folk tale, legend or historical episode told by a TTS narrator over AI-generated stills, original score and burned subtitles; multi-part, short vertical trilogy or one long video | `references/narrated_story_series.md`; if an optional private layer is installed, follow its routing for this pipeline first (it overrides) |
| Explainer storyboard | A screen-demo tutorial that walks one case through a closed loop of steps; the output is a page-by-page script and shot list, not a cut | `references/explainer_storyboard.md`; if an optional private layer is installed, follow its routing for this pipeline first (it overrides) |

## Workflow

Paths (`scripts/`, `references/`) are relative to this skill's folder. Run scripts with the machine's Python launcher (`python`, `python3` or `py`).

1. **Brief.** Ask only what you cannot infer: deliverables (16:9 / 9:16 / 1:1 / 360), length, mood and tempo (`references/editing_grammar.md`), music source (C09), must-include moments, text language, **on-screen text style and font pair (ask every video; show rendered options, see `references/typography.md`)**, whether the whole edit is done in Studio or mastered locally (H3). Agree a short shot list.
1b. **Direct.** Read `references/directing_grammar.md`; write a chapter plan: **quantity**, **ruler** (a real object, ideally a whole person), **reveal move** (1.5-2.5 s), **intensity knob** (cut density or move amplitude), the chapter's look and the ending. Sort footage into **reframe-able** (static or slow camera) and **already-moving** (lock direction only, add no moves). Parallax moves go to `references/capture_checklist.md`. Studio behaviours listed as untested in the references stay untested until tried.
2. **Environment.** `python scripts/av8d_env.py --json`; `scripts/studio_labels.py` translates labels into the UI language.
3. **Inspect footage.** `python scripts/probe_media.py <files> --json` (insv / LRV / insp / flat / equirect, 10-bit HLG, missing audio or 360 metadata).
3b. **Select.** Follow `references/selection_review.md`: watch long clips whole and take the seconds where something happens (C12), trim the camera's stop-gesture and any whip by per-frame displacement (C08), sweep every direction of a 360 (C19), build the speech list (C10), check the blacklist (C16). A 360 review version must come from FlowState footage, never LRV (C07).
4. **Edit in Studio** per `references/operation_playbook.md` and `references/studio_ui_map.md`:
   - new project in project editing mode with the deliverable's ratio first; a 360 deliverable is its own **2:1** project (no keyframes or Movement templates there);
   - stabilize first (FlowState; Direction or Horizon Lock for vehicles); build the timeline; reframe with `references/camera_moves.md`;
   - transitions, effects, text, music per `references/transitions.md`, `references/effects_filters.md`, `references/audio_sfx_music.md`; vertical shorts per `references/shorts_collage.md`;
   - export a short **Mark area** test first for anything that only shows after export (speed, Motion Blur, interpolation); heavy renders only after a `--quick` preview (C25).
5. **Export** per `references/formats_export.md`.
6. **Post (only if needed)** per `references/post_ffmpeg.md`: `post_audio.py` (SFX over music, ducking, loudness), `post_fx.py` (reverse, freeze), `spatial_meta.py` (360 metadata), `caption_cards.py` (animated caption cards with open-source fonts, `references/typography.md`). Narration and subtitles: `references/voiceover_subtitles.md`.
7. **Verify.** `qa_sheet.py` contact sheets at every caption, transition and join (+-0.4 s); `probe_media.py` on the final file; loudness per C23; content check on the file itself (spectrogram, frames, boundary frames: C20). Numeric plan check (starting points): holds about 40 % of runtime (vertical about 20 %); special transitions only at chapter joints or event points, hard cuts at least 80 % (85 % in the anime sample); peak runs both intensity knobs 2-3 s at most; no more than 3 flashes in any second. Tell the user exactly what was checked; never claim success from an export dialog alone.
8. **Deliver.** Clickable local path, one original file, no phone version, private uploads only (C22); ask once about leftover intermediates (C21); record rejections and blacklist entries.

## Hard rules

Studio safety:
- New project only; never modify the user's existing projects, account, subscription or global preferences unless asked. Never sign in or out.
- If computer-use access is denied, stop and ask; do not inject input by other means. Keep originals untouched; write outputs to new files.
- Respect Studio's limits (`references/troubleshooting.md`): keyframes and Deep Track cannot share a span; panoramic transitions need two adjacent 360 clips; one audio lane; Motion Blur only at >= 2x; no reverse or freeze in Studio.
- Studio 6.0.4 renamed "Media page / Project page" to "media editing mode / project editing mode".

House rules (full text, reasons and checks in `references/house_rules.md`):
- C01 Forward only: no reverse, no loop-replay to pad length; lengthen by shooting or generating more. Sole narrative exception: a locked-off lip-sync base plate (see house_rules).
- C02 Crop is fine, distortion never.
- C03 No blurred-background padding (only behind-the-scenes phone clips).
- C04 People complete (head and feet); the camera holder needs only the head.
- C05 Split screen and zoom-punch are allowed (downgraded 2026-10-18) but must be refined.
- C06 Shorts are true 1080x1920 vertical, one original file; align crop windows at joins.
- C07 360 review versions use official FlowState footage, never LRV splices.
- C08 No fast whips or shakes in the film; always trim the camera's stop-recording double shake.
- C09 No Studio or app library music or SFX (personal non-commercial licence).
- C10 Duck music 8-10 dB under on-camera speech only; cut after the speaker finishes.
- C11 360 framing includes body and feet; no-action shots 4-6 s, 360 look-around at most about 8 s.
- C12 Take the seconds where something happens; drop static-subject clips; trim the preparation.
- C13 Opening highlight about 5 s of the best scenery, no intimate hugs, music fades with the song.
- C14 Short bursts of 3-5 shots, each at least half a beat, at most 3 bursts, 8-12 s apart, fast track.
- C15 Even the first version has a few transitions or effects at joints.
- C16 Rejected assets go on a permanent blacklist with a build assert; only the user can lift it.
- C17 Narration and subtitles use the global chain `start[i]=max(anchor[i], end[i-1]+gap)`, assert zero overlap.
- C18 Locate a reported timestamp by probing frames of the final file first.
- C19 Search every direction of a 360 (behind first lost); food shots show food entering the mouth.
- C20 Acceptance checks content structure, not only numbers.
- C21 After each finished video task ask about leftover intermediates; never original footage.
- C22 Never push video through chat tools or make a phone version; uploads are private.
- C23 No loudnorm on final mixes or single stems (voice included): measure, fixed gain, alimiter; -14 LUFS, true peak <= -1.5 dBTP.
- C24 Thumbnail type and colour follow the mood; offer 2-3 variants.
- C25 Quick preview before heavy renders; a spec change means kill and rerun.
- C26 Use generation quotas when they reset; upload privately as soon as a build is done.
- C27 Music-video wardrobe: modern, loose, oversized; no slim leather, turtleneck or chelsea boots.

## Reference map

| File | Read when |
|---|---|
| `references/house_rules.md` | Always before a video task: C01-C27 and extra rulings |
| `references/operation_playbook.md` | Before the first click; whenever an action does not stick |
| `references/studio_ui_map.md` | Locating panels, tabs and shortcuts (Windows and macOS) |
| `references/directing_grammar.md` | Step 1b: chapter plan, looks, recursive ending |
| `references/capture_checklist.md` | Planning the shoot; sorting reframe-able vs already-moving footage |
| `references/selection_review.md` | Step 3b and 7: selection, probing frames, content gate |
| `references/camera_moves.md` | Choosing and building reframe moves |
| `references/editing_grammar.md` | Pacing, shot length, transition mix, standing rulings |
| `references/transitions.md` | Picking a Studio transition; same-frame cuts |
| `references/effects_filters.md` | Effects, filters, color, stickers, text, title and lyric cards |
| `references/typography.md` | Caption card styles, copywriting, placement, open-source font pairs, `fetch_fonts.py`, `caption_cards.py`, film end-title reference |
| `references/shorts_collage.md` | Vertical shorts and the seven collage techniques |
| `references/audio_sfx_music.md` | Music, SFX, licensing, speech ducking, loudness |
| `references/formats_export.md` | Input formats, flat vs 360 export, metadata |
| `references/post_ffmpeg.md` | Anything Studio cannot do |
| `references/ffmpeg_pitfalls.md` | Before writing ffmpeg commands |
| `references/voiceover_subtitles.md` | Narration, TTS, subtitle timing |
| `references/techniques_catalog.md` | Looking up a named editing technique |
| `references/failure_modes.md` | Known failures and fixes |
| `references/workflow_evidence.md` | Evidence discipline and workflow skeleton |
| `references/x6_capture_notes.md` | Insta360 X6 capture and metadata notes |
| `references/ai_director_stats.md` | Measured pacing statistics of camera-app auto edits |
| `references/ai_generated_shots.md` | AI-generated video shots |
| `references/multi_angle.md` | Turning a fixed-camera clip into multiple angles |
| `references/travel_pipeline.md` | End-to-end travel video pipeline |
| `references/narrated_story_series.md` | Narrated story series: episode split, TTS narration, AI stills, original score, hooks, upload |
| `references/explainer_storyboard.md` | Explainer storyboard: three-column frame, one case, closed-loop steps, shot list |
| `references/tools_landscape.md` | Comparing outside tools and services |
| `references/troubleshooting.md` | Errors, stuck exports, platform differences |
