# Transitions in Insta360 Studio

## How Studio transitions behave

- Project editing mode -> **Transitions** tab -> Transition Library. Items download on demand (small badge on the thumbnail).
- Drag the thumbnail onto the **joint** between two clips on the main track (`left_click_drag` works).
- A transition **overlaps** the two clips: total length does not change, so captions and music keep their timing.
- Selecting a placed transition opens a Transition tab in the right panel: name, a duration slider and Reset (spot-tested on 6.0.8; the string files also mention Transform). Typing a duration after a double-click on the field was not re-checked.
- Restrictions shown by Studio:
  - **Panoramic transitions** need two adjacent **360** clips with more than 0.2 s of continuous clip on each side of the joint ("no space" / "type mismatch" errors otherwise).
  - Observed in a **2:1 (360 Panorama) project** on 6.0.8: the transition library shows **no Panorama group** at all (only Basic, Camera move, Effects, Glitch, Nature, Other). Panoramic transitions are therefore for flat-ratio projects with two adjacent 360 clips; in a 360 deliverable choose from Basic (Glow Sweep was applied and rendered there) and do not look for the Panorama group. In a 16:9 project on the Mac (6.0.8, zh-TW) the library listed 基本、全景、相機動作、特效、故障、自然、其他, so the Panorama group is there in flat projects.
  - Keyframes and transitions: a 0.8 s 過曝 (overexposure) transition on a split inside a keyframed pan did not change the pan timing: the pan kept its rate before and after the bright peak, following timeline time. Dropping the transition did not change the project length.
  - Inside a transition you cannot Deep Track or drag to reframe.
  - Transitions cannot be copied ("Transition can't be cloned"); place each one by hand.
  - Non-panoramic library items declare which project ratios they support; some support only 16:9 and 9:16 (for example a grid-split transition), others add 1:1, 4:3, 3:4 and 21:9. In a 1:1, 4:3 or 2.35:1 project, expect some items to be unavailable and test the chosen one on the real project ratio.
- Internally Studio stores panoramic transitions with resource IDs such as `..._PANO_ZOOM_ZOOM`, `..._ADVANCE_ROLL`, `..._RESMALL_PLANET`, `..._PAN_ROTATE` - a zoom-through, a barrel roll, a tiny-planet pass and a rotating pan. Insta360 describes the library as camera-movement, special-effect and 360 options "such as Tiny Planet or barrel roll".

## Library catalogue (Studio 6.0.8, measured 2026-11-09)

The library is online content and changes; item names are **not** in Studio's string files, so there is no official en-US or zh-TW name to look up. Names below are the zh-CN names shown in the measured UI, with an unofficial English gloss after a tilde where the meaning is clear. Counts are what the library listed that day (134 items). The left-hand groups are filters, not scroll anchors.

| Group (zh-CN) | Items | Flat-OK? | Examples (zh-CN, ~ gloss) |
|---|---|---|---|
| 基础 Basic | 40 | yes, also 360-to-flat | 辉光扫描 (~glow sweep), 闪黑 (~dip to black), 闪白 (~dip to white), 眨眼 (~blink), 模糊闪白, 放大叠化, 快速翻页, 立方体, 对角滑屏1/2, 网格1-3, 上移/下移/左移/右移 |
| 全景 Panorama | 10 | **no: 360 only** (globe icon on the thumbnail) | 小行星 (Tiny Planet), 反转小行星 (~reverse tiny planet), 旋转 (Rotate), 垂直旋转, 缩进 (~zoom in), 全景左滑/右滑/上滑/下滑, 向左下 |
| 运镜 Camera move | 18 | yes | 极速左移/右移, 向左/右/上/下甩入 (~whip in), 顺时针/逆时针旋转, 穿梭1-3, 3D左旋/右旋/左上/右上, 色差顺时针 |
| 特效 Effects | 46 | yes | 光谱, 电光, 燃烧, 传送门1/2, 激光扫描1/2, 快门1/2, 胶片漏光1-4, 光斑拖尾1-3, 撕纸1-3, 魔法星光, 动感骑行多屏 |
| 故障 Glitch | 6 | yes | 干扰, 故障 1-3, 故障4, 失真 |
| 自然 Nature | 7 | yes | 海水1-5, 雪花1/2 |
| 其他 Other | 7 | yes | 层叠, 时钟转场, 风车, 窗格, 纵向擦除, 横向开场, 高亮分屏拼贴 |

Some names appear in two groups (e.g. 虚焦转场, 泛光, 缩进): they are separate resources.

Spot-tested behaviour:

| Item | Result |
|---|---|
| Panorama > Tiny Planet between two consecutive 360 clips | Applied; default length 2.5 s; project total length unchanged (overlap). Needs a download first (about 5 s). |
| Basic > Glow Sweep between a 360 clip and a flat clip | Applied; default length 0.5 s; bright line sweeps across the frame. So the "360 only" rule applies to the Panorama group, not to Basic. |
| Panorama transition dropped on a flat-to-360 joint | Refused with "this transition can only be used between two consecutive panoramic segments". |

Default lengths differ per item; set the length in the Transition tab. Defaults of the other items were not measured.

## Material continuity

Starting points from a reference 3D presentation and anime sequences (measured 2026-11); untested in Studio on both Windows and macOS (recipe level).

- Take the **last frame of the previous shot as the material** of the next: white into white, sky into sky, an object that fills the frame as a clean base, or a matching shape and position across a hard cut. An occluder (spray, a pillar, a passer-by) filling the frame is a good place to cut; the next shot emerges from another occluder.
- **Special transitions only at chapter joints or event points.** Inside a chapter, hard cut (hard cuts at least 80 % here; 85 % of cuts in the anime sample). Dissolves about twice per film.
- Length for travel footage: 0.3-1 s; only a long-form climax goes toward 2-3 s (the references used 1.9-3.4 s).
- **Overlapping start**: the new shot starts moving before the transition ends (delay about 0.55x the transition length in the reference). **Untested: how Studio interpolates keyframes inside a transition (it blocks reframing there, see above).** The safe substitute is a hard cut or a very short transition.
- Object morphs (a page folding into a boat) are impossible in Studio; use a shape-aligned hard cut.

## Same-frame transitions: change person, place or object inside one frame

Source: a frame-level analysis of 47 official music videos from one game franchise (6,441 transition units, 24 fps mostly; 2026-10). A **same-frame** transition swaps the person, place or object while the framing stays: 28.2 % of all units (26.8 % median per video; 25.3 % after removing two outlier videos). Numbers below are from that study (some are single verified cases, not library statistics); the Studio recipes are this project's translation.

Findings to apply directly:

1. **Composition does the work, not effects.** 57 % of same-frame cuts had 0 frames of effect (42 % pure hard cuts); 76 % of new subjects were readable on the cut frame. Where an effect is added the median length is **6 frames (about 0.25 s at 24 fps)**: 1-8 frames 63 %, 9-16 frames 19 %, over 16 frames 18 % (long ones are section-level transitions, e.g. a full white of about 1 s).
2. **Anchor ranking**: position 65 % (A1), light colour 21 %, shape 15 %, object 15 %, person fixed while the background changes 11 %, action 9 %; 62 % of cases use a single anchor. Position error targets: within **5 % of frame width** is safest; at about 15 % a second anchor (hand, pose, shape) must carry it; at 20 % or more do not rely on position.
3. **Position templates** (x, y as fractions of frame width and height from the top-left): face centre (0.50, 0.38) with face height about 20 % of frame height; whole body axis x = 0.50 with height about 85 %; circle centre (0.50, 0.50) with diameter 55-70 % of the height; horizon or bright band at y = 0.52-0.65.
4. **Most common companion effects**: white flash 15 %, in-shot transition 13 %, glitch or style insert 12 %, dissolve 9 %, smoke/fire/energy 8 %, foreground occluder 8 %. Across all transitions, 50 % are pure hard cuts.
5. **Cuts are not locked to the beat.** Same-frame cut points within +-50 ms of a beat: 15.9 % against a 15.8 % random expectation; on eighth notes 33.7 % against 31.6 %. The impression that every cut hits the beat is not supported. What does hit the beat is the **brightest frame, the fully occluded frame, or the action-complete frame**.
6. **Where a few videos do lock, they lead, not lag**: cut on the beat to 3 frames before it (0 to about -100 ms at 30 fps); only 1 video in about 8 phase-locked ones cut late. Lead by 1-4 frames is a style of a minority, not a law.
7. **White flash placement** (two variants): (A) brightest frame on the beat, the new subject readable about 3-10 frames after (24 fps, about 0.13-0.4 s); (B) brightest frame 2-4 frames early, the new subject's readable frame on the beat. **Occluder**: the black frame 1-4 frames before the beat, the reveal frame on the beat. **Action**: complete frame on the accent, cut about 4 frames early.
8. **Do the section seams exactly, the rest by length.** The first beat of a section (chorus entry, a drop, the bass returning) is the cut worth making exact; you may change the picture one beat before the section so that the first beat lands on the new picture (an example led by about 49 ms).
9. **Density follows sections** (per 10 s, video medians): intro 2.5 hard cuts, average shot 4.0 s; verse 4.2 / 2.4 s; pre-chorus 3.9 / 2.6 s; chorus 4.7 cuts, effect transitions 4.4 (double the verse), 2.0 white or black flashes / 2.1 s; bridge 3.9 / 2.6 s; final chorus 5.4 cuts, 1.85 s, effects 4.0; outro 2.4 / 4.2 s; end card 1.1 / 8.9 s. Flashes almost only appear in choruses.
10. **For a 120 BPM, 4/4 track** (one beat 0.5 s, one bar 2 s, 15 frames per beat at 30 fps): intro 8 bars (16 s) about 4 cuts, one same-frame shape-to-shape; verse 8 bars about 7 cuts (2-3 of them same-frame, 3-4 effects, mostly 1-frame flashes and inserts); chorus 8 bars about 8 cuts nearly all with an effect, 3-4 same-frame, about 3 flashes, **a large transition on the first beat**; bridge 8 bars about 6 cuts, one or two 1.5-2 s dissolves or a long take; outro 4 bars about 2 cuts of about 4 s, one slow dissolve or a return to the intro motif; final chorus about 9 cuts at 1.85 s, reusing verse material faster.

### The 21 techniques (names, recipe, difficulty)

| # | Technique | Gist (24 fps units unless said) | Difficulty |
|---|---|---|---|
| 1 | Position-aligned hard cut (swap person or place) | Align subject to a template position, 0 frames of effect; to hit the beat put it on the beat to 3 frames before | low |
| 2 | Person fixed, background changes entirely | 0-8 frames; the background changes 1-4 frames early | low-mid |
| 3 | Light-colour relay / pre-tint | The next shot's colour enters the old shot about 3 frames early | low |
| 4 | Same-composition carousel | 2-24 frames per shot, one shot per beat or faster than eighth notes | low-mid |
| 5 | Teaser insert | Insert one frame of the new world 4 frames early, then fall back (the teaser frame is not on the beat); this is the basis of the teaser sticker in `shorts_collage.md` | low |
| 6 | White flash / light burst hiding the cut | 2-26 frames; brightest frame on the beat, or see item 7 above | low |
| 7 | Occluder transition (lens cover black, foreground sweep) | 1-6 frames; black before the beat, reveal on the beat | low-mid |
| 8 | Whip / action continuation | 3-7 frames; fastest frame on the beat | mid |
| 9 | Shape to shape | 0-2 frames; circle to circle, arch to arch, a ring to a lens | low |
| 10 | Object relay | 0-9 frames; the same object continues in the next place | low |
| 11 | Push-through / pull-out | 8-64 frames; the world changes on the beat | mid |
| 12 | Smoke, fire, energy wrap then clear | 6-14 frames; the burst 4 frames early, the new scene on the beat | mid-high |
| 13 | Aligned dissolve, background change during a move | 4-54 frames; not beat-locked | mid |
| 14 | Shape-mask reveal, frame in frame | 4-8 frames; start on the beat, reveal about half a beat later | mid |
| 15 | Style or colour-plate insert | 1-6 frames; on the beat or 1 frame after | low |
| 16 | In-shot change of person or place | event-driven | mid |
| 17 | Stepped push-in / pull-out on one axis | 2-6 frames per step, stuttering accents | low |
| 18 | **Tiny planet swaps the person** (360 only) | 0 frames; the swap cut needs no beat, the cuts into and out of the planet segment sit on the beat | low |
| 19 | **Water-line crossing** (360 only) | 2 frames at the line, about 1 s underwater before; on an onset, not on the beat grid | mid |
| 20 | Reflection cuts to the real thing | 0 frames to a continuous move; not locked | low-mid |
| 21 | Gaze reveal | 0 frames; follows the eyeline, not the beat | low |

360 footage has an edge: you can re-frame any clip so its subject sits at the same template position (a re-frame changes only yaw, pitch and FOV; see `camera_moves.md`). Techniques 1, 2, 9, 18 and 19 are the ones MV productions need CG for and a 360 camera gets by re-framing. Techniques 18 and 19 are the first to try; the ffmpeg commands for them were only verified on synthetic footage, not on a real 360 recording.

### Cuts and music

Measured with an onset-phase grid, not the beat tracker (see `selection_review.md` section 11). Cut on events (a flash peak, a fully covered frame, an action completion), do not chase every beat; only make the section seams exact. Do not cut late.

## Picking one

| Purpose | Choose | Length |
|---|---|---|
| Most cuts | No transition (hard cut on a beat or a motion peak) | 0 |
| Energy between two moving 360 shots | panoramic rotate / pan transition, or a yaw whip built from keyframes (`camera_moves.md`) | 0.15-0.3 s |
| Big moment, drop in the music | barrel roll / spin | 0.25-0.45 s |
| Change of place or time | zoom-through, or flash to white / black | 0.1-0.4 s |
| Opening / ending | tiny-planet transition or a Tiny Planet keyframe bookend | 1-2 s |
| Calm or emotional | dissolve | 0.5-1 s |
| Flat clip on either side | a non-panoramic transition, or a flash effect over a hard cut | 0.2-0.4 s |

Rules of thumb (see `editing_grammar.md`): hard cuts carry 80 %+ of an edit; no three flashy transitions in a row; give each fast transition a matching whoosh in post (`audio_sfx_music.md`); in a 360 (2:1) deliverable prefer hard cuts and slow dissolves - fast spins in a headset cause discomfort.

## A soft blur-and-push dissolve made outside Studio

For two shots with different viewpoints, where a plain cross-dissolve looks like a ghosted double exposure, build the transition frame by frame in a script: the outgoing picture zooms in about 7 % while blurring up to a Gaussian sigma of about 26, the incoming picture starts at the same zoom and blur and settles back to sharp, and the two overlap with ease-in-out weights. Length 1.5-1.8 s works for an opening, a section change and an end card. Place the transition only on a frozen frame or other stretch with no speech (hold the last and first frames long enough for this), and if a subtitle would run into the start of the transition, end it early; check by listing the transition ranges and confirming no subtitle overlaps them. Render the frames into a fresh folder and assemble with `-frames:v n` (see `ffmpeg_pitfalls.md`, section 1).

## Building a transition from keyframes instead

When the library item does not fit, or the clips are not both 360:

1. Whip: last 0.15 s of clip A yaw +90 deg (Slip-In Slip-Out), first 0.15 s of clip B starts at -90 deg and settles to 0. Cut between them.
2. Zoom-through: FOV 100 -> 40 on the last 0.2 s of A, FOV 40 -> 100 on the first 0.2 s of B.
3. Roll: roll 0 -> 180 deg on the last 0.25 s of A, 180 -> 360 deg (= 0) on the first 0.25 s of B.

For real motion blur on these, set the short segments to >= 2x speed and turn on Motion Blur (export-only).
