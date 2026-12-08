# Vertical shorts and collage techniques (Shorts / Reels)

Rules for vertical shorts, plus seven techniques taken apart frame by frame from a public short-video template (a promo short from the Threads account muse.templates, link https://www.threads.com/@muse.templates/post/DfWSUfAjGYb , 13.2 seconds, 9:16, 30 fps, 39 cuts). Method: three analyses each measured frame by frame, the results were merged into 27 techniques, and each technique was then challenged by another analysis trying to overturn it; the outcome was 22 confirmed, 4 overturned and 1 undecidable. Only the confirmed items with corrected numbers are collected below; the overturned items are listed at the end.

**Important premise**: Insta360 Studio cannot do most of these techniques (no subject cutout, no frozen stickers, no control over handwriting fonts, no per-frame masks). Studio's role is to **choose angles, frame, and export flat clips**; stickers, title cards and fast-cut scheduling must be done in external post-production (ffmpeg, PIL, macOS Vision, HyperFrames and the like). Each technique below has a "Studio" line.

## 1. Basic rules for vertical shorts

- **True vertical** (C06): 1080x1920, 16:9 cropped to fill 9:16, with subtitles and titles overlaid on the picture; no letterbox version and no phone version; the crop window may move per segment, and the window position must be aligned between segments (to avoid ghosting).
- **People complete** (C04, C11): vertical cropping keeps people by moving the window per segment, not by shrinking the picture.
- **Frame 1 must have something**: social previews stop on the first frame, so the first frame cannot be a full-black fade-in.
- **A hook in the first 1-2 seconds**: the strongest picture, action or a question. The "ordinary opening" of a short must be compressed to <= 1.5 seconds (`directing_grammar.md`).
- **Safe zone**: keep text and faces out of the top 14%, bottom 35% and 6% on each side (Meta Reels ad figures, applied conservatively to all three platforms; at 1080x1920 about 270 px top, 670 px bottom, 65 px each side). For vertical, always set full-frame PNG overlays to be unaffected by the safe-zone shift.
- **Fast-cut rule** (C14): a burst has 3-5 images at a time, each at least half a beat, at most 3 bursts per video, 8-12 seconds between bursts, fast rhythm with fast songs; selection excludes close-ups of strangers and whip-pan frames; check each image individually.
- **Sound**: speech ducks the music (C10); the end fades out by default (see the trade-off under "Sound" in technique 7).
- **Keep shots steady**: long shots (20 frames or more) are either locked off or a constant-speed slow push; a 5-frame fast-cut shot may have fast but constant-speed movement (walking, pan, follow), with no whip or sudden stop; no speed change within one shot.
- **Unified subject matter matters more than unified color**: the template has no unified filter; it ties the whole video together with subject matter (city symbols, the same protagonist).
- **Selection motifs** (added from the template's completeness review, for use in selection):
  1. A protagonist in a fixed outfit runs through the whole video (the same person appears in about 15 shots, and the same outfit is recognizable within 5 frames); use a travel companion as the protagonist and use plenty of their back view and footsteps. When single-person back views multiply, ask the user whether that conflicts with "1-2 personal photos per video" (that rule was originally about photos).
  2. First-person POV as a kind of shot (holding something, looking down at footsteps, holding an umbrella, 4 shots in total); with 360 footage, pull the pitch down to get the footsteps.
  3. City symbols appear repeatedly (yellow taxis in 11 shots, traffic lights in 9, a large bridge in 3; the same car turns from a postcard image into a sticker and then into a live scene). Pick 1-2 motifs and prefer them as the subjects of teaser stickers.
  4. Adjacent shots change viewpoint sharply (straight-down, high-angle follow, low-angle in turn); with 360 footage, changing the pitch is enough.
  5. Dark and rainy shots are concentrated in slow sections, and sunny and bright shots in fast sections, segmenting by light.

## 2. The seven techniques

### Technique 1 Cutout teaser sticker
- **What it does**: for the **5 frames before** each cut in a fast-cut sequence (30 fps; 4 frames at 24 fps; for slow footage that should be clearly readable, 8-12 frames), cut out the subject from the **first frame of the next shot** and paste it, frozen at its original position and size, on the current shot; when the cut arrives, the picture changes to the next shot with the subject landing at the same position. A fast cut of 6 cuts per second therefore reads as one continuous line. The template uses it 28 times.
- **Specs**: hard edge (no feathering), no outline, no shadow, no entrance animation when it appears; the sticker is a static image that does not move during the 5 frames, while the shot underneath plays normally; subtitles sit above the sticker. It appears 5 frames before the next cut (frames c-5 to c-1); only long shots may have a teaser pop up mid-shot.
- **How**:
  1. First finish the **sticker-free** cut as usual (framing, grading and speed changes all done); the stickers must be cut from this finished video's frames, not from the 360 original or ungraded footage, otherwise position and color will not match.
  2. List the frame numbers c (first frame of the new shot, counting from 0) of the cuts that get a teaser.
  3. For each cut: ffmpeg grabs frame c -> cutout produces a grayscale mask -> threshold 128 hard edge -> transparent PNG (full-frame size, position unchanged) -> overlay by **frame number**: `overlay=0:0:enable='between(n,c-5,c-1)'` (use frame numbers, which are unaffected by rounding of seconds; grab frames with `-fps_mode passthrough`).
  4. Manual version for a single cut: `ffmpeg -i base.mp4 -vf "select=eq(n\,360)" -fps_mode passthrough -frames:v 1 c360.png`, then after the cutout `ffmpeg -i base.mp4 -loop 1 -framerate 30 -i sticker.png -filter_complex "[1:v]format=rgba[s];[0:v][s]overlay=0:0:shortest=1:enable='between(n,355,359)',format=yuv420p[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 16 -c:a copy out.mp4`.
- **macOS cutout (nothing to install)**: use the system's built-in Vision `VNGenerateForegroundInstanceMaskRequest` and write a small Swift program (`swiftc -O`, about 1 second) that **outputs only the grayscale mask**, leaving pixel compositing to Python. About 0.1-0.2 seconds per image.
  - Pitfall (CoreImage color shift): the PNG extracted by ffmpeg carries a BT.709 tag, and CoreImage's `generateMaskedImage` output is converted to sRGB, making the whole sticker darker by about 9 and shadows by about 12, so the seam is visible at a glance; turning color management off makes it brighter by +56 instead. So do not composite with CoreImage; take only the mask.
  - Pitfall (the subject picker cannot pick buildings): when a person is in the frame it gives only the person; facades and signals produce no result at all. To tease a building or signal, use a manual polygon mask, or switch to a cut whose subject is a person, car or object. Person segmentation (`VNGeneratePersonSegmentationRequest`) is weak on low-resolution dark clothing, so the default is the subject mask.
  - Quality check: if the mask area is below 1% of the frame or above the cap (`sticker_max`, default 0.75, or 0.3 when needed), skip the sticker; check the edges on both light and dark backgrounds after cutout.
- **Studio**: cannot do it (no subject cutout, no frozen stickers; the sticker library has only preset shapes). External post-production.
- **Where to use**: the opening hook fast cut of vertical shorts and the entrance of burst sections (at most one per section); in long videos, at most once at a chapter transition, with the lead stretched to 8-12 frames and a soft edge (an approach like `--thr 0 --feather 1.5`), and do not use a hard-edged collage. Prefer travel companions and the selection motifs as subjects.

### Technique 2 Out-of-shot sticker
- **What it does**: paste a subject that is **not** in the shot into another shot. Two kinds: (a) scale-mismatch gags (the template has a giant seagull and a van floating above the sidewalk), (b) pasting a travel companion into a place where they were not in frame (normal proportions; it effectively lets the protagonist appear early at another location). The template does it 4 times, all on "shots without a teaser".
- **Specs**: the same hard edge, no outline or shadow, frozen for the whole 5 frames.
- **How**: cut out as in technique 1, then crop to the alpha bounding box (`cv2.boundingRect(alpha>0)`) and use overlay's `scale` with x/y to enlarge and position: `[1:v]scale=420:-1,format=rgba[s];[0:v][s]overlay=240:460:shortest=1:enable='between(n,0,4)'`.
- **Notes**: the subject is best cut from the same trip and same color tone of footage, otherwise the color mismatch is visible at a glance; check the edges on light and dark backgrounds first.
- **Quantity**: scale-mismatch gags suit vertical shorts only, **once per video**; the version that moves a companion to another place can be used in both long videos and shorts.
- **Studio**: cannot do it. External post-production.

### Technique 3 Thin-line handwritten slogan static layer
- **What it does**: a thin-line handwritten slogan fixed for the whole video (the template has four lines, staggered left and right, each tilted about 8-9.5 degrees), **fully visible from frame 1, with position, shape and brightness unchanged throughout and no entrance or exit animation**, still complete on the last frame and disappearing with the hard cut. Pure white (stroke center luminance about 253-255, neutral with no color cast), no outline, no shadow (the 1-2 gray levels of halo measured is compression ringing, not design), nearly opaque. The text is always on the top layer; do not put "text behind the subject".
- **Readability cost (check first)**: in the template's 395 frames, 180 frames have a bright background at the text edge (p75 >= 150), and text over a white flag or an overcast river scene is almost unreadable. Pure white without a frame suits only dark scenes; for bright backgrounds (bright autumn foliage, white walls, sky, snow) run a subtitle readability check first, and if needed add a very light shadow or change position.
- **How**: make one transparent PNG with PIL or ASS (or an ASS subtitle) and overlay it over the whole video; for multiple lines staggered left and right with a slight tilt per line (`\frz` or rotation). One font for both Chinese and English: on macOS HanziPen TC is closest to single-line pen handwriting (it has Chinese), and Hannotate TC is the second choice (heavier and neater, good for small text on dark backgrounds); brush, regular-script, rounded and playful fonts do not resemble this technique. For English only, Noteworthy Light or Chalkboard SE Light can be used. For projects published to a public repo, switch to OFL fonts (for example Nanum Pen Script, Gaegu, no Chinese).
- **Studio**: Text can do static text (Basic > Default text, no entrance animation), but the available font range and handwriting style are untested, so single-line handwriting cannot be guaranteed; go external for an exact copy.
- **Where to use**: the opening title of vertical shorts (social previews stop on the first frame).

### Technique 4 Same-position subject relay
- **What it does**: the person in the previous shot is frozen as a teaser sticker, and **the same person starts from the same position** walking forward in the next shot. The template's second fast-cut section uses it at least 4 times, as that section's main rhythm device; the second group is about 19% smaller than the first. In essence it is "technique 1's teaser sticker plus the subject starting at the same spot in the new shot", i.e. a match cut.
- **How**:
  1. Grab one frame from each of the two shots, cut out that person's mask, and compute the bbox center (cx, cy) and height h.
  2. **360 footage**: use framing to align B to A's position and size: delta yaw = (cxB - cxA) / frame width x horizontal FOV, and the same for pitch; for size, use `tan(fovB/2) = tan(fovA/2) x hB/hA` to get the new fov. After changing keyframes, grab and measure one frame again; it converges within two rounds (**this procedure has not been tested in practice**).
  3. Ordinary footage: align with `crop` plus `scale` (scale factor = hA/hB).
  4. After alignment, overlay the companion sticker from B's first frame 5 frames before the cut, as in technique 1.
- **Where to use**: in long videos, as a match cut when changing location (the companion stands at the same place in the frame in both locations, without breaking the slow rhythm); in shorts, to chain the movement line in a fast cut. Aim for position error within 5% of frame width (see the position anchors in `transitions.md`).
- **Studio**: framing alignment (Reorient, yaw / pitch / FOV keyframes) is possible, but the sticker part is not.

### Technique 5 Pulse-driven burst
- **What it does**: cutting density follows the music's pulse pattern.
  - **Slot**: a metronome-style fast cut with one cut every 5 frames (30 fps = 166.7 ms; 4 frames at 24 fps or 23.976 fps); speed within a shot is constant, with no speed changes.
  - **Anchor only one cut**: in each fast-cut section, align only **one** cut to the music, then continue at a fixed frame count and let it drift slowly (the template drifts about 5 ms per cut, the median absolute error across 33 cuts is about 52 ms, and in the vast majority the **picture precedes the sound**). The first section anchors cut 1 (re-entering after a beat break, less than 1 frame early); the second section anchors cut 3 (the hit where the pulse returns). The start of a burst may enter 1-2 slots earlier than the pulse.
  - **Segmentation rule**: first see whether the music has a regular dense pulse (the template has one about every 172 ms). Sections with a dense pulse -> fixed-slot fast cut; sections where the pulse disappears and only a sustained tone remains -> long shots at about 1 cut per second, with cuts placed on the strongest single accent (about 1 frame early). **Judge by the regularity of onsets, not by volume or per-bar loudness** (the template's slow sections are as loud as its fast ones, so per-bar loudness cannot separate them).
  - **Closing slow-down**: the last 2 slots of a burst do no relay and are plain hard cuts; then a closing shot of 10-15 frames (2-3 slots), choosing the steadiest locked-off shot with a person or subject; then a hard cut to the black text card (technique 7). Too short feels like a bad cut, too long becomes another breathing section.
  - **Opening long-shot hook**: the first 1.5 seconds (46 frames) are a nearly motionless wide establishing shot (drifting about 1.4% of frame width over 1.33 seconds, no push or pull) with the slogan present at frame 0; 5 frames before the cut, the next shot's subject enters as a sticker, with timing aligned to the music break; in a long video this can be stretched to 3-5 seconds with a place name and date.
- **Overall structure "slow, fast, slow, fast, close"** (shares of the template's 395 frames = 13.2 seconds): opening long shot 11.6%, fast cut one 12.7% (10 shots x 5 frames), breather 28.1% (4 shots of 35/28/21/27 frames, about 1.1 cuts per second, not on the slot grid), fast cut two 29.1% (23 shots x 5 frames), closing shot 3.0%, black text card 15.4%.
  - **Trade-off**: the template's bursts of 10 shots and 23 shots **exceed the user's fast-cut cap**. Apply C14: 3-5 images per section, each at least half a beat (about 7-8 frames at 30 fps, not a fixed 5 frames), at most 3 sections per video, 8-12 seconds between sections, with the first section landing where the drums enter or rise. Keep the template's structure (slow-fast-slow-fast-close, anchor one cut per section, closing slow-down), but follow the user's cap for the number of images and sections.
  - For long videos, relax the slot to 8-12 frames and use it only for quick flips through details of stalls or close-ups; for scenery shorts, include only one detail burst.
- **Tools**: the onset autocorrelation classification (pulse section / sustained section) must be written yourself (`librosa` onset envelope -> autocorrelation); Studio's Auto Edit cannot produce shots shorter than one bar.
- **Studio**: what it can do is split into small segments of a fixed frame count (Ctrl / toolbar split, see `operation_playbook.md`) and change the view preset segment by segment; music segmentation and stickers are not possible. Fixed slot lengths can be aligned on the timeline using whole frames.

### Technique 6 In-frame print / postcard reveal
> Note: what the template directly corresponds to is the "handheld postcard prop" and the relay of "image on the postcard -> sticker -> live scene"; the "photo print" version separately corresponds to the common Polaroid-entrance collage frame. What follows is a synthesis of the two.

- **What it does**: during shooting, hold a city postcard (or a photo print) into the frame (first-person, low angle, legs in frame); in post, use **that card itself** in the picture as the teaser sticker for the next shot (frozen), and in the next shot the card moves with the hand, or the image on the card turns into the next live scene. The template relays the same symbol (a taxi) from the image on the postcard -> teaser sticker -> live scene, accomplishing the "reveal" through picture-in-picture.
- **Photo-print entrance (collage frame)**: the photo pops in from off-screen, scaling up with a pop sound effect, with a white-bordered print as the frame (paper texture, washi tape and torn-edge title cards are one family of collage elements). **Pick only one frame type per chapter** (photo print or digital-camera viewfinder, one or the other); long videos have many photo sections, so alternate the two frame types so repetition over a multi-day trip does not become tiresome.
- **How**: the card is a shooting prop, not an editing technique; in post, handle it as in technique 1 (teaser sticker using the card mask). The photo-print entrance is made externally with PIL as a transparent layer, ffmpeg overlay with an `ease_out_back`-style pop curve, and a program-synthesized pop sound effect. When footage is already shot, pick only from existing shots with a handheld object (tickets, souvenirs, maps); if there are none, skip it and keep it as a composition idea for the next shoot.
- **Studio**: the card in frame is a matter for the shooting side; Studio handles only framing and cut points; stickers and the photo-print entrance are not possible.

### Technique 7 Black-background handwritten end card
- **What it does**: the last roughly 2 seconds of a vertical short drive traffic (for example to a long video or the channel). Template: two lines of handwriting centered on black, **fully visible from the first frame**, entering with a hard cut, completely still, no fade in or out; 61 frames (2.033 seconds), 15.4% of the picture.
- **Specs**: pure black background `#000000`; the same handwriting (the same kind as the technique 3 slogan), letter height about 0.6-0.7 times the slogan's, tilted about 4 degrees; no logo, icon, badge or URL; at most 8 Chinese characters per line, two lines; length 1.5-2.0 seconds.
- **Sound (the opposite of the default rule, so weigh it)**: the template's music stays at full volume and then stops hard at the end (only dropping in the last 25 ms), with no fade-out. This skill still **fades out** by default (`audio_sfx_music.md`, the closing spirit of C13), and switches to a hard stop only when the user wants a loop feel; with a hard stop, add a very short 15-20 ms fade-out at the end (`afade=t=out:st=<total length-0.02>:d=0.02`) to avoid a pop from cutting mid-waveform. "Helps the loop connect back to the opening" is only an inference and does not hold (the opening is a light intro, and a hard stop from full volume back into it is not seamless).
- **How**:
  - ASS (PlayRes 1080x1920, handwriting font about size 128, two lines centered, `\frz4`) plus `color=black:s=1080x1920:r=30:d=2.0,ass=endcard.ass`, joined to the main video with `concat`; both parts need the same size, SAR, fps and pixel format.
  - Example: `ffmpeg -i body.mp4 -i music.wav -filter_complex "[0:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p[a];color=black:s=1080x1920:r=30:d=2.0,ass=endcard.ass,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v];[1:a]atrim=0:${TOTAL},asetpts=PTS-STARTPTS[aud]" -map "[v]" -map "[aud]" -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k out.mp4`; compute `${TOTAL}` as a number in the shell first (do not write `${TOTAL-1.5}`, which bash treats as default-value syntax); `-shortest` trims the sound to the same length as the picture, so do not add it if you want to keep the tail.
  - An ordinary card should also be "fully visible from the first frame": if the title card in the assembly flow you use always fades in, first make the fade-in switchable off.
- **Studio**: a title card can be made with Text as static text, but the black solid background, the handwriting font and "complete on the first frame" are all untested; go external.
- **Where to use**: the last 2 seconds of a short; the ending of a long video is not suited to replacing its original closing section with this 2-second card.

## 3. What Studio can and cannot do

| Technique | Inside Studio | External post-production |
|---|---|---|
| 1 Teaser sticker | No | Cutout (Vision), freeze, overlay |
| 2 Out-of-shot sticker | No | Same, plus scaling and placement |
| 3 Handwritten slogan | Static Text works, font untested | PIL / ASS transparent layer |
| 4 Same-position relay | Framing alignment works (yaw / pitch / FOV) | The sticker part |
| 5 Pulse-driven burst | Split and framing work; no music pulse analysis | Onset autocorrelation classification, slot scheduling |
| 6 Print picture-in-picture | No (shooting prop) | Sticker, photo-print entrance layer and sound effect |
| 7 Black end card | Static text works, background and font untested | ASS plus concat |

## 4. Overturned or rejected items (do not redo)

- **Leftover stickers** (a sticker left over from the previous shot): overturned; there are none in the video, all are teasers of the next shot. The three-layer stacking and the bicycle echo also fall with it (the bicycle is in fact also a teaser sticker).
- **Fast cuts mixed with photos or freeze frames**: overturned; no photo can be found in the video; what holds is "the fast cuts use lots of nearly still locked-off live shots, with no speed change within a shot".
- **The deep blue sky is a sky replacement**: undecidable, and it conflicts with the warm film-look style, so do not do it.
- **Natural realistic grading, no grain**: do not copy; borrow only the idea that "unified subject matter matters more than unified color".
- **Music hard stop**: not adopted as the default (see technique 7).
- **Hard cuts throughout**: all 39 of the template's cuts are hard cuts, which is the default practice anyway (`editing_grammar.md`), but still follow C15 and place a few transitions in the first version; the trade-off between shorts and the template's style is: the sticker-collage style uses hard cuts, and other styles use a few transitions at chapter boundaries.

## 5. Collage elements that already exist beyond the template

Paper texture, washi tape, stickers, torn-edge title cards, photo-print entrance, receipt card (closing), big clashing-color English place names, and beat-synced fast cuts form the outer frame of a "collage paper feel" short; choose one of this or the digital-camera viewfinder overlay (REC, battery, date stamp, with a shutter sound) as the frame for a photo dump; do not use both in the same chapter. Photos: at most one flip section per chapter, group photos first.
