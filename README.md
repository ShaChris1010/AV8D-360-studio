# AV8D-360-studio

[繁體中文](README.zh-TW.md)

An agent skill that is the **single entry point for video work**: planning, selecting, editing, reviewing and delivering. It lets an AI agent **edit video in Insta360 Studio** (desktop, Windows and macOS) by operating the app with computer use - flat 16:9 / 9:16 / 1:1 cuts reframed from 360 footage, and full 360 equirectangular deliverables - plus small cross-platform ffmpeg tools for the things Studio cannot do, and a set of house rules and techniques for travel films, vlogs and vertical shorts.

> Unofficial community project. Not affiliated with, endorsed by or sponsored by Insta360 (Arashi Vision Inc.) or Higgsfield. See [DISCLAIMER.md](DISCLAIMER.md).

## What it gives the agent

- **Operation playbook** for Studio's Qt interface: what to click, what to read back, and the quirks that make clicks and drags silently fail.
- **UI map** of media editing mode and project editing mode (6.0.4+ names and the older "Media/Project page" names), shortcuts, preferences, Windows vs macOS differences.
- **Camera-move recipes**: cinematic camera-control vocabulary (crash zoom, whip pan, YoYo zoom, road rush, tiny-planet bookends, speed ramps...) translated into Studio reframe keyframes, with honest "approx / not possible" labels.
- **Editing grammar**: shot length vs music bars, transition mix, tempo presets (calm / dynamic / chaotic / single shot), 9:16 safe zones, 360-specific cutting rules.
- **House rules** (27 numbered rules, each with reason and how to check; Traditional Chinese): forward-only footage, no distortion, people complete, speech ducking, loudness, thumbnails, quick previews, blacklists, delivery and cleanup.
- **Selection and review**: how to pick the seconds worth cutting, find whips and stop-gestures by per-frame displacement, search a whole 360 sphere, and prove the final file is right (contact sheets at every join, spectrogram, boundary frames).
- **Directing grammar**: a quantity, a ruler, a reveal move and an intensity knob per chapter; a look per chapter; recursive endings.
- **Vertical shorts and collage techniques** (teaser stickers, cut-out stickers, a static hand-written slogan layer, same-position relay, pulse-driven bursts, in-frame print reveal, black hand-written end card) with frame counts, and what Studio cannot do.
- Also: AI-generated shots, multi-angle from a fixed camera, a travel-film pipeline and a tools landscape (see the reference map in `skills/av8d-360-studio/SKILL.md`).
- **Transitions, effects, filters, stickers, text, music and SFX** know-how, including the Studio music licence limits.
- **Formats**: Insta360 insv / insp / LRV, flat MP4, equirectangular MP4; flat vs 360 export; 360 spherical metadata.
- **Scripts** (Python 3.9+, need `ffmpeg` / `ffprobe`):

| Script | Does |
|---|---|
| `av8d_env.py` | Finds Studio, its version, UI language and string files; finds ffmpeg |
| `studio_labels.py` | Translates Studio UI labels between languages using Studio's own string files |
| `probe_media.py` | Classifies footage (insv dual-fisheye, LRV proxy, insp, flat, equirect tagged/untagged...) |
| `qa_sheet.py` | Contact sheet at given timestamps (optionally a flat preview of equirect frames) |
| `spatial_meta.py` | Checks or injects 360 spherical metadata (v1 + v2) without touching the original |
| `post_audio.py` | Layers sound effects over the exported mix, ducks music, normalizes loudness |
| `post_fx.py` | Reverse a span or insert a freeze frame, keeping codec, color and 360 metadata |

## Requirements

- Insta360 Studio 6.0.x (Windows 10/11, or macOS 13+ on Apple silicon).
- An agent that can control the desktop. For Claude: Claude Code / the Claude desktop app with **Computer use** turned on, and access granted to "Insta360 Studio" when asked.
- Python 3.9+ and ffmpeg/ffprobe on PATH (or set `AV8D_FFMPEG` / `AV8D_FFPROBE`).

## Install (Claude Code)

```
/plugin marketplace add ShaChris1010/AV8D-360-studio
/plugin install av8d-360-studio@av8d-360-studio
```

Other agents that read the Agent Skills format can use `skills/av8d-360-studio/` directly.

## Use

Ask in plain language, for example:

- "Cut a 30-second vertical short from these X5 clips in Insta360 Studio, dynamic tempo, two crash zooms on the jumps."
- "Make a 16:9 travel film from today's 360 footage, calm tempo, tiny-planet opening and ending, my own music file."
- "Export this project as a 360 video for YouTube and check the metadata."

The agent agrees a short shot list with you, works in a **new** Studio project, exports a short test range for anything only visible after export, and verifies the final file (contact sheet, probe, loudness, 360 metadata) before reporting.

## What it will not do

- Sign in or out, change your Insta360 account, subscription or global preferences, or edit your existing projects unless you name them.
- Bypass a declined computer-use permission.
- Pretend a reframe is a real camera move: camera moves in Studio are reframes of your own 360 footage (direction, FOV, projection), never parallax. Generating footage with AI models is covered only as guidance in the references, not by the Studio workflow.
- Promise that Studio's built-in music is cleared for monetized uploads (it is licensed for personal, non-commercial use).

## Platform status

| | Windows | macOS |
|---|---|---|
| Skill text | corrected against spot tests on Studio 6.0.8 | operation notes from live use on 2026-11-28/29 (Studio 6.0.8); the rest from documentation |
| Scripts | tested locally (pytest) | CI workflow configured, not yet run |
| Live Studio operation | **spot-tested** (9 items, Studio 6.0.8, one machine, X6 footage); plus one end-to-end acceptance run by a fresh agent in a clean folder (16:9, 9:16 and 4K 360 exports, checked from the files, not watched in a 360 player) | **used live on 2026-11-28/29** (macOS desktop, Studio 6.0.8, non-English UI): background computer use clicks buttons, drags and edits text fields; dropdowns and the native open panel need full-screen control; a 2:1 project with FlowState and 8K 30 fps H.265 panorama export works; Cmd+B does not split (toolbar button). **Not yet done**: a formal acceptance run, Studio's built-in transitions, effects, text and music, Deep Track, 5.7K export |

"Spot-tested" means one live trial per item, not full coverage. Details and the list of what was and was not measured: [docs/PLATFORM_MATRIX.md](docs/PLATFORM_MATRIX.md).

## Related projects

- [insta360-studio-mcp](https://github.com/MuhammdQasim/insta360-studio-mcp) - a Windows-only MCP server that gives an agent a screenshot and click control layer over Insta360 Studio. It complements this project: that one provides the control layer, this one provides editing knowledge, camera-move recipes and cross-platform post-processing scripts. Use this skill with it or with plain computer use; neither depends on the other.
- [google/spatial-media](https://github.com/google/spatial-media) - the reference tool for Spherical Video V1/V2 metadata. `scripts/spatial_meta.py` covers a narrower job (check and write v1 + v2 on the MP4 files this skill produces, no dependency beyond Python and ffmpeg) and does not replace it.

## Development

```
python -m pytest tests -q
```

Tests build their own small media with ffmpeg; no Studio install is needed for the script tests.

## License

MIT - see [LICENSE](LICENSE). Insta360, Insta360 Studio, FlowState and Deep Track are trademarks of their owners; names are used only to describe compatibility.
