# Effects, filters, color, stickers, text and templates

All of these live in project editing mode as tabs above the preview. Library items download on demand.

## Effects

- **Effects** tab -> Effect Library (also Mask Effect / Vignette).
- An effect sits on its own track above the video and applies to whatever is under it.
- Drag with a segmented drag (`left_mouse_down` -> several `mouse_move` -> `left_mouse_up`); one-shot drags usually fail.
- Dropped near the end of the timeline, an effect can extend the film: split at the old end and delete the tail, or drag the effect's right edge back.
- Use effects to punctuate (a flash on a cut, a glitch on a beat drop), 0.2-0.6 s long, not as wallpaper.
- An effect's visible animation can be much shorter than its segment. Mac check (2026-12-04): "Color Pixel" made a 3 s segment; in the export the picture turned black-and-white at the segment start (mean saturation about 0) and came back to colour through a top-to-bottom pixel-block reveal in about 1.3-1.6 s, pixel particles were gone by about 1.8 s, and the rest of the segment looked unchanged. Check the export frame by frame before relying on segment length.
- On the Mac (zh-TW UI) many effect names show in English (Color Pixel, Camera Open, Travel Intro, Click Focus), not the zh-CN names below.
- Like transitions, each effect package declares the project ratios it supports (some only 16:9 and 9:16); check on the real project ratio.

### Effect catalogue (Studio 6.0.8, measured 2026-11-09)

Library content is online and changes; effect names are **not** in Studio's string files, so no official en-US / zh-TW names can be looked up. Names are the zh-CN names from the measured UI (unofficial gloss after a tilde). 253 items in 10 groups; almost all need a download first. Groups are filters, not scroll anchors. Same-named items in different groups are different resources.

| Group (zh-CN) | Items | Examples |
|---|---|---|
| 推荐 Recommended | 41 | 渐隐 (~fade out), 渐显 (~fade in), 开幕/闭幕 (~curtain open / close; the 闭幕 bars suit a letterbox close), 摄像机开场, 速度线, 暗角, 倒计时, 黑白胶片, 变焦, 撕纸 |
| 出入场 Intro/Outro | 53 | 3D翻转, 对角扫屏, 动感模糊, 水花飞溅, 书本翻页, 旋涡开幕, 撕纸开场 |
| 边框 Frames | 26 | 白胶片, 相机边框, 取景器, 取景框1-4, 复古黑框1/2, 录制框, 播放界面 |
| 动感 Dynamic | 27 | **闪光 (~flash)**, 波纹扩散, 霓虹射线, 摇晃缩放, 抽帧幻影, 灵魂出窍, 心跳, 变速缩放, 热浪 |
| 氛围 Ambience | 16 | 飘落金片, 梦幻光斑1-3, 雪 1/2, 星火, 荧光粒子, 灰尘粒子 |
| 光 Light | 25 | 胶片漏光1-3, 星光, 光斑1-5, 光晕, 烟花光晕1-4, 镜头光斑, 柔光-纯白/暖黄 |
| 影视 Cinematic | 29 | 电影画幅 (~letterbox), 电影噪点1/2, 划痕1/2, 噪点1-3, 开机/关机, 全剧终, 鱼眼 (Fisheye) |
| 故障 Glitch | 12 | 信号故障, 数字雨, RGB分离, 花屏故障, 纯闪白 |
| 分屏 Split Screen | 15 | 两屏, 三屏, 四屏, 九屏, 上下镜像, 跑马灯 |
| 动画 Animation | 9 | 黑白线描, 火焰 1/2, 电光划痕, 激光扫光, 卡通质感 |

Spot-tested behaviour (Dynamic > Flash, on a flat clip):

- Dropped onto the timeline above the main track with a segmented drag; Studio **creates an effect track above the main track on its own**, and the effect starts where it was dropped. The right panel's Effect tab shows only the name: **no adjustable parameters**.
- The flash is a brightness spike at the start of the effect: in the export, mean brightness jumped from about 126-129 to peaks of 166 and 182 in the first seconds of the effect and was back to a lower baseline by 23.5 s. Default effect length is roughly 2.9 s (read off the timeline width; **not measured** precisely). Trim it to the 0.2-0.6 s advised above.
- Whether other effects behave differently on 360 clips versus flat clips was **not measured**.

## Filters (Studio >= 6.0.2)

- **Filters** tab -> Filter Library. The tab is shown directly only when the left panel is wide; otherwise it sits under the ">" overflow button. Items need a download first.
- Spot-tested (Black & White > B&W-1): the "+" button applies the filter **directly to the clip under the playhead**; there is **no separate filter track**. The clip shows the filter name as a tag before its file name. The right panel jumps to the Imaging tab, whose top section holds the filter name, opacity (**default 70**, so the result is not fully black and white), Delete and Apply to All. Saturation in an export fell from about 20-28 to about 3-4 (mean saturation, ffmpeg `signalstats`). Studio refuses a filter at an illegal position (for example over a gap).
- One look per film (or per chapter). Filters stack with the clip's own color adjustments - check skin tones after applying.

### Filter catalogue (Studio 6.0.8, measured 2026-11-09)

159 items in 13 groups, all needing a download; names are zh-CN (not in the string files, so no official English). Groups: 推荐 Recommended (13), 风景 Landscape (16), 运动 Sports (19), 夏日 Summer (8), 夜景 Night (18), 人像 Portrait (15), 相机模拟 Camera simulation (13), 复古胶片 Retro film (17), 风格 Style (15), 节日 Festival (9), 美食 Food (3), 黑白 B&W (6: 黑白-1 to 黑白-6), 城市 City (7: 城市-阴1-3, 城市-晴1-4). Useful starting points for travel footage: 推荐 > 自然补光, 天空增色, 绿树碧水; 风景 > 画面去灰, 自然增色; 运动 groups per sport (骑行, 滑雪, 冲浪, 潜水, 摩托).
## Color (per clip, media or project editing)

Adjust sliders: Exposure, Brilliance, Highlights, Shadow, Contrast, Brightness, Black Point, Saturation, Vibrance, Temp, Tint, Definition. Extras: Color Plus, Clarity Plus, LUT import, Anti-Flicker, Remove purple fringing, Remove Grain, AquaVision (underwater). Copy/paste attributes (right-click) spreads one clip's settings to others.

Practical defaults for 360 travel footage: small positive Brilliance/Vibrance, Shadows up a little, Highlights down a little; match clips shot at the same time of day before applying a filter. Do not grade 10-bit HLG footage as if it were SDR - convert deliberately or keep HDR export.

## Stickers (Studio >= 6.0.6)

- **Sticker** tab -> Sticker Library; several sticker tracks allowed.
- Transform: position, scale, rotation, horizontal/vertical flip.
- Animations (16): Pop In, Fade In, Zoom In, Zoom Out, Slide Up / Down / Left / Right, Spin Out, Fade Out, Blink, Bounce, Flip, Rotation, Scroll Text, Scroll Subtitles - grouped as Entrance, Exit and Loop. Set the animation duration and loop speed in the detail panel.
- Never cover faces or the key action; keep inside the platform safe zone (`editing_grammar.md`).

## Text

- **Text** tab -> library (category "Basic", item "Default text"); several text tracks allowed since 6.0.6.
- Type the text, then press **Tab** to apply. Select the text segment on the timeline before changing Size, Position, Rotation, Opacity or Color.
- The text track can be hidden when the timeline area is short: drag the divider between preview and timeline upward.
- One idea per caption, on screen for at least ~1.5 s plus ~0.3 s per word; appear and leave with the moment it labels.
- For a 360 (2:1) deliverable, place text in the default forward view and keep it small; it is rendered onto the sphere.
- For text in a language the font cannot show, preview a frame first; fall back to a burned-in caption made in post if glyphs are missing.

Spot-tested (6.0.8):

- "Basic > Default text" needs no download. A text segment is created on a **new text track at the very top of the timeline**, starting at the playhead, about 3 s long. Its panel has the text box, color, opacity and Transform (size, position X/Y, rotation). Negative Y moves the text down.
- Library templates (download first) have **no name labels**, only animated preview thumbnails; the panel shows only text boxes (Text 1, Text 2...) and Transform, no color or opacity. Categories and counts: Popular 37, Vlog 16, Title 23, Travel 27, Holiday 6, Time 7, Location 14 (the Location ones carry camera-model tags). Pick by the preview text.
- Changing the text: click the box, End, Shift+Home, paste, **Tab**. Triple-click does not select all; double-click on a number selects part of it (a pasted "150" became the 1000% maximum).
- Text animation presets: **not measured**.
- Sticker library: 13 groups (Popular, Earth Online, Travel, Autumn, Journal, Magazine, Collage, Tech, Insta360, Handwriting, Line, Animation, UI). Stickers have no name labels either; not tested beyond listing the groups.

## Templates and Auto Edit

- **Template** tab: ready-made edit templates (music + cuts + effects). Auto Edit on Home builds a cut from selected clips (needs at least 3 clips or more than 30 s in total, each clip at least 4 s): analysing scenes, picking highlights, syncing to the beat, adding transitions and filters.
- Useful as a fast first draft; template music falls under the same licence limits as library music (`audio_sfx_music.md`).
- Multiview (Ctrl/Cmd+Shift+M) shows several angles of one 360 clip for quick angle picks (modes: Split and Replace, Add Keyframe, Combo).

## Hit flash, shake vocabulary and photosensitivity

From studio-produced anime sequences and a reference 3D presentation (measured 2026-11); numbers are starting points; **untested in Studio on both Windows and macOS (recipe level)**.

- **Hit flash**: 1-4 frames, only at the instant of contact (a dive entering water, a high five, a firework burst). Brightness rises about +30 to +70 of 255 and returns within 2-3 frames; it can be a glow inside the frame rather than the whole picture. It marks an event inside a shot; it is not a transition (a flash transition is in `transitions.md`). Studio: trim the Dynamic > Flash effect to a few frames (default about 2.9 s). A turning point can use a desaturated flash frame instead.
- **Shake, four kinds**: Studio's effect library has no adjustable shake (see Wiggle in `camera_moves.md`; do not turn off FlowState).

| Kind | Parameters | How |
|---|---|---|
| Stepped | a jump every 3 frames; first 8 jumps 8-14 % of view height, then 1-2 %; about 1.8 s; then a hard cut | Curve 6 (None) keyframes; steps export-checked on the Mac (`camera_moves.md`) |
| Threat side only | steady micro-shake on the threatening subject's close-ups, the hero's shots stay steady; seen in one dialogue scene only (low confidence) | Post, manual |
| Impact, three stages | approach; hit at 28.5 % of the move; decay exp(-6.5u) over about 0.15 s; x about 5.4 Hz, y about 6.9 Hz (two different frequencies, so it does not feel mechanical) | Post, manual (ffmpeg crop/rotate with per-frame expressions) |
| Breathing hand-held | period 10-90 s, roll 0.1-0.7 deg | Post, manual |

- **Photosensitivity rule**: no more than **3 flashes in any second** (WCAG 2.3.1). Convert from frames per cycle at the real frame rate: a flash every 8 frames is 3.0 Hz at 24 fps but 3.75 Hz at 30 fps. At 30 fps use a cycle of 12 frames or longer (for example one 2-frame flash per 12 frames, 2.5 Hz). **No frame-by-frame strobing**: do not copy the alternating bright/dark frame bursts of action sequences into public videos.

## Review rulings on effects, text and thumbnails

- **Effects must feel new and ad-like, never cheap.** A zoom-punch was called "too cheap" and a static vignette was rejected for a whole film ("I want dynamic transitions, not a vignette"); both were reactions to crude output, not bans (house rule C05, downgraded 2026-10-18 to reference). Split screen and push-ins are allowed if refined. Preferred: a typewriter caption with keyboard sound, seamless view-pan stitching, transitions that land on the beat. Default to one scene after another unless the user asks for a split.
- **No blurred-background padding** (C03) and no distorted aspect (C02). Behind-the-scenes phone-portrait clips are the only place a padded frame is acceptable.
- **Fonts.** For Chinese text on screen render the whole string and check for missing-glyph boxes before the long render. Chinese and English on screen; no local-script text in the picture (font coverage).
- **Thumbnails** (C24): style follows the mood. Warm, lazy content: a serif or italic face and earth tones (sand, terracotta, cocoa, olive) with a warm glow and a white main title; cold or dark mood: your default style. Offer 2-3 variants and mark a recommendation. Over bright windows or sky add two dark shadow layers (blur 22 / alpha 235 / offset +10, and blur 4 / alpha 170 / offset +4) and lift the sand colour; render transparent PNG in PIL and overlay with an alpha fade (less font-escaping trouble than `drawtext`).
- **Teaser stickers, cut-out stickers, a hand-written slogan layer and a black end card** are not Studio features; see `shorts_collage.md` for the recipes and for what Studio can and cannot do.

## Title and lyric cards (programmatic animation)

For song title cards, lyric cards, vertical-short cards, beat-synced effects, loops and lyric-only motion videos, built outside Studio (HTML frames rendered with a headless browser, or any frame-exact renderer). Collected from a motion-design case library (prompt-motion.com and the public skill repositories it links to: Leonxlnx/cinetic, Rieranthony/product-film-skill, buildfast-skills/generative-film, the hyperframes community skills; creators' methods only, no footage reused).

- **The beat grid is the single time source.** Fix the detected result into one `beats.json` (BPM, first downbeat in seconds, bar length, per-bar stem loudness) and compute every card, effect and cut from it; never type seconds by hand (typed sync points were 8-11 frames off in practice). Write times as bar/beat/16th, e.g. `b(12, 2, 1)`, and convert to frames at output. Every event lands on a 16th-note grid line (or states why not), checked by script before rendering. A run of consecutive entrances (letters, lines, list items) snaps to 16ths with the first on a beat. If the BPM is known, pass it in rather than letting a detector guess again, and check the detected beat spread.
- **Read the sections first.** Print per-bar loudness for drums, bass and vocals; mark intro, verse, pre-chorus, chorus, bridge and drop bar ranges in `beats.json`. Section changes and the biggest visual reveal follow the music's own event (a drop, the whole band stopping, a re-entry). The final title holds where the bass leaves; the ending lands on the ring-out. Film length is a whole number of bars; cutting the intro short is usually right.
- **Lyric cards.** Start times follow the **vocal onset**: forced alignment (stable-ts) or Whisper word times often start late, so spot-check the first line of every section against the vocal stem and move the start earlier (rap sections tend to enter early). Reveal word by word as **whole words**: never spell a different word partway, never show half a glyph; for Chinese avoid a soft left-to-right wipe across a character, use per-character fade or whole-character pop. **Hold time**: once text resolves it stays at least 36 frames plus 6 frames per word (60 fps, English rule); no Chinese measurement exists, so use "do not disappear before the line is sung, stay at least 0.6 s after" as the floor and tune by watching. **Text being read moves at most about 3 px per frame** (60 fps): a card may breathe but the line being read must not travel.
- **Audio-picture alignment.** If it does not line up, **move the picture, not the sound**; audio leading the picture by more than about 45 ms reads as "sound first". Landing sounds sit on the contact frame, pop-ups mid-motion; whooshes start 100-450 ms early with the peak on the biggest picture moment. For reactive visuals (glow, particles, waveform) precompute the amplitude into a per-frame array and read it at render; do not sample live playback.
- **Sound density for music videos: restrained.** The song is the sound; title cards and transitions get **no** effects by default. Consider a few effects only in sparse passages (cold open, title assembly), the same sound every time for the same action at the same level. (One source says about 5 designed effects per 10 s, another says every visual event; music videos use the restrained school.)
- **Rendering.** Every frame is a pure function of time (`seek(t)`); no CSS transitions, `setTimeout` or `requestAnimationFrame` accumulating state, so frames can be rendered in parallel and only one section re-rendered. Motion blur: render 4 sub-frames per frame and blend with ffmpeg `tmix` (fast cards and transitions only). Output the picture silent and mux the audio last. For 4K, multiply canvas size by the scale factor and scale `shadowBlur` and filter blur by hand too.
- **Before delivery.** A beat contact sheet (one still per beat) shows at a glance whether each event lands where intended and whether any beat is empty or overcrowded; frame 0 must show something (not a black fade-in); end with the audio decayed to 0 plus at least 1 s of silence; for loops compare the frame difference at the seam against the film's average difference (never reverse a loop, C01); loudness -14 LUFS with true peak under -1 dBTP after AAC; play the final output once end to end, especially the text-heaviest frames and the ending, and optionally ask a person who has not heard the song to name a lyric or the title.
- **Prompt template for asking a model to write a card animation**: (1) inputs: audio path, `beats.json`, lyric timing file, font, output ratio and resolution, viewing context (phone vertical or desktop horizontal); (2) direction: mood and reference in a line or two; (3) structure: BPM, bar count, what happens on each beat of each section ("120 BPM, 7 bars, something happens on every beat"); (4) build: pure time function, headless browser frame-by-frame, transparent PNG or direct video, sub-frame motion blur; (5) gotchas: the rules above, missing CJK glyphs, strip environment flags that break the browser launch; (6) start: ask for the inputs first and show the state list on the beat grid before writing any code. Record model, effort, ratio, font, material and output format for each run; change one condition per revision.
- **Product idea, not a current feature**: a lyric-only motion video (audio + lyrics + programmatic animation) costs close to nothing compared with a live-action music video and suits several vertical lyric-card shorts per song; ask the user before starting it, it is a new product line.
