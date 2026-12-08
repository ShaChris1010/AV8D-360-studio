# Multi-angle: turning a fixed single-take shot into a multi-angle version

Method: take a video from a phone or camera that stayed fixed, with no cuts, split it into small 4-6.5 second segments, use AI (Seedance video-reference generation) to move each segment to a different camera position, then join them back and lay the original full-length audio over the result.
Method source: the article "AI Camera Angle Swap" on the wilson-men.tw blog https://wilson-men.tw/ai-camera-angle/ (2026-10-03) and its quick-start pack v3. This file keeps the original's rules for splitting, choosing angles and prompts, turns the manual steps in the video editor into scripts (`scripts/angle_cut.py`, `scripts/angle_merge.py`), and adds the fal route and the real-face risk.
For rules shared with shot generation see `ai_generated_shots.md`; for tools and prices see `tools_landscape.md`.

## 1. When to use it and when not

- **Suitable**: videos from a phone or camera that stayed fixed with no cuts. For example people talking at a dining table, a fixed camera on someone singing, cooking in a kitchen, a tripod vlog.
- **Not suitable**: the original shot itself moves or has cuts; faces cannot be seen while speaking (after the angle change the lip shapes will not match); very poor audio pickup (the original audio is used in the end). If it does not qualify, say so plainly and do not force it.
- **Do not use this trick on 360 footage**: 360 footage can already be framed any way you like, so go straight to flat reframing, which is free and gives real picture.

## 2. Process overview

1. Understand the video (length and ratio, who says what at which second, who is in the frame, what the original angle is).
2. Split into segments (`angle_cut.py suggest` -> `cut`).
3. Choose angles.
4. Write prompts (one per segment).
5. Generate: **first try two angles on the shortest segment at low resolution**, confirm that the angle and faces are right, then generate the whole split video, and only at the end rerun at high quality. Do not start with the whole video at high quality.
6. Join back and lay the original audio (`angle_merge.py`), then play it through once and watch the lips.

### Step 1: understand the video first

Look up what you can yourself, and ask the user only about what cannot be found (at most 4 questions per batch).
- Length and ratio: read with ffprobe.
- Who says what at which second: make a transcript (speech recognition; timestamps in noisy environments cannot be trusted and need checking against the waveform); if there is no recognition engine, ask the user to paste the subtitles.
- Who is in the frame, what they are wearing, what the original angle is: grab a few frames and look yourself.
- What to ask the user: how many angles they want, whether there is a shot they must have (for example "the second the sauce falls should be shot from the floor looking up"), and whether each person can provide one clear front-facing photo.

### Step 2: split into segments

```
python scripts/angle_cut.py suggest <source> [--min 4 --max 6.5]
python scripts/angle_cut.py cut <source> <output folder> <cut points, comma-separated>
```
- **Each segment 4-6.5 seconds; with a 0.5-second tail added, the uploaded file does not exceed 7 seconds**. Beyond 7 seconds, people's motion and lip shapes start to drift.
- Cut where a sentence finishes or an action completes. `suggest` picks the longest silent gap within the 4-6.5 second window and cuts as late as possible inside the gap.
- When the last segment is shorter than 4 seconds, `cut` automatically extends backward and overlaps the previous segment, records `use_from`, and the join uses only the latter part.
- It outputs each `segNN.mp4` (re-encoded so it can cut exactly, keeping the original audio for easy checking, though the audio is not used during generation) and `segments.json`; after generation fill each segment's new video path into the `generated` field.
- Both scripts support `--ffmpeg`, `--ffprobe` and `--json`; ffmpeg is located in the same order as the other scripts (argument, `AV8D_FFMPEG`/`AV8D_FFPROBE`, PATH).

### Step 3: choose angles (three rules)

1. **The new angle must differ a lot from the original**: change **at least two** of height, distance and direction. If the original is a high-angle overhead shot, switch to an eye-level or low-angle close shot, not another kind of overhead.
2. **While someone is speaking**: the face and mouth must be fully in frame, for example a front medium shot, a front close-up, a slight low angle, an over-the-shoulder shot. Never show only half a face; either fully in frame or the person completely out of the picture.
3. **While no one is speaking**: you can use a floor close-up, hand close-up, object macro, side view, view from behind, or a straight-down overhead.

Use 2-3 angles per segment; more than that gets blurry. The highest success rates are with the **front close-up and the floor close-up**; use these two for the first try.

### Step 4: write prompts

One per segment. Write in Chinese by default, and switch to English if the Chinese results are poor. For 2-3 angles use template A; when a segment needs only one new angle, or template A keeps generating the original angle, use template B.

**Template A (Chinese; kept as the pasteable prompt string)**
```
把 @Video1 重新拍成多機位的版本，在下面的時間點切換到完全不同的攝影機位置。

人物、服裝、場景、道具和每個動作的時間都照原片。不要新增任何動作，不要讓任何人看鏡頭。

參考圖（都是原片裡的同一個人，不要換人）：
- @Image1 只用來決定【第一個人】的臉和髮型。
- @Image2 只用來決定【第二個人】的臉和髮型。
忽略參考圖的背景，衣服照原片。

鏡頭表：
【0.0】–【秒】秒：【角度 1】
【秒】–【秒】秒：【角度 2】

每個新角度都要跟原片明顯不同，不是【原片角度】。
有人講話時，他的臉和嘴巴要完整入鏡。

長度跟原片一樣。真實畫面。不要文字、不要字幕、不要慢動作。
```

**Template A (English)**
```
Recreate @Video1 as footage from a multi-camera shoot, cutting between
clearly different camera positions at the exact timecodes below.

Keep the same people, outfits, location, props and roughly the same
timing of every action. Do NOT invent new gestures. Do NOT make anyone
look into the lens.

REFERENCES (these are the same people, do NOT replace anyone):
- @Image1 defines ONLY <person 1>'s face and hairstyle.
- @Image2 defines ONLY <person 2>'s face and hairstyle.
Ignore the background of the reference photos. Clothes stay exactly as in @Video1.

SHOT LIST:
[0.0-x.x] <angle>
[x.x-y.y] <angle>

Each new shot must look clearly different from the original camera:
NOT <original angle>.
When someone talks, keep their face and moving lips clearly visible.

Same duration as the source video. Photorealistic.
No text, no captions, no slow motion.
```

**Template B (single angle)**
```
Recreate @Video1 as footage from a completely different camera: <new camera>.
Only show <who>. <other person> is completely outside the frame.
Describe the frame: <what is where: top / bottom / left / right, which way they face>.
Keep the same person, outfit, location, props and roughly the same timing.
@Image1 defines ONLY his/her face and hairstyle.
This is NOT <original angle>. The camera height and distance must be clearly different from @Video1.
Same duration as the source video. Photorealistic. No text, no slow motion.
```

**Angle lexicon**

| When | Plain description | English prompt wording |
|---|---|---|
| Speaking | Front eye-level medium shot, face and mouth fully in frame | `Front medium shot at eye level, his face and moving lips clearly visible` |
| Speaking | Front eye-level close-up | `Front close-up of her face at eye level` |
| Speaking | Close-up shot from a slightly lower position looking up | `Medium close-up from a slightly lower camera angle` |
| Speaking | Over the shoulder from behind, shooting the other person | `Over-the-shoulder shot from behind her, his face clearly visible` |
| Speaking | Slow push-in to a face close-up | `A smooth slow dolly-in from a medium shot to a close-up of his face` |
| Not speaking | Extreme close-up with the camera lying on the floor | `Extreme close-up at floor level, the camera lying on the floor` |
| Not speaking | Extreme close-up of both hands | `Extreme close-up on his hands` |
| Not speaking | Object macro | `Macro detail shot of the <object>` |
| Not speaking | Eye-level 90-degree side profile | `Profile side shot at 90 degrees, eye level` |
| Not speaking | Following shot from behind | `Shot from behind him, following him` |
| Not speaking | Straight down from directly above | `Camera on the ceiling exactly above, lens pointing straight down at 90 degrees` |

**Phrases never to write in prompts**: do not write "Copy the actions 1:1" or "Keep EVERYTHING exactly the same"; these two sentences pin the picture back to the original angle. When there are no photos of the people, delete the reference-image paragraph and remind the user that faces may not look like the real people.

### Step 5: generate (choose a route)

**Route A: manual on the web (default; always use this route when real faces are involved)**
- Tools: the official Dreamina (https://dreamina.capcut.com/ai-tool/home?type=video , choose the Seedance 2.5 model, new users get a free quota) or waigo "AI Video Edit (Seedance 2.5)" (zh-TW: AI 影片修改（Seedance 2.5）) (https://waigo.ai/tool/seedance-25/edit , Chinese-language interface, billed in credits, about 700-1,000 credits per 5-6 second clip).
- For each segment, compile a phone-friendly delivery sheet for the user to paste from, giving "which video to upload, which person photos (order = @Image number), the full prompt".
- Form: choose auto for ratio and seconds, **turn generated audio off**, try 480p first, and rerun in high quality once satisfied.

**Route B: fal API, automatic (only for non-real people or AI characters)**
- Model `bytedance/seedance-2.0/reference-to-video`: the prompt references `@Video1`/`@Image1`, `resolution` starts at 480p, `generate_audio` off, `duration` set to that segment's length. For parameter details see section 5 of `ai_generated_shots.md`.
- **Real-face risk**: Seedance 2.5 on fal always returns 422 for any recognizable real face; 2.0 has also, since 2026-09-24, refused realistic footage generated from the user's own face. The official word is that a 422 may still be charged, so **do not resend an input set that was rejected**. For real faces use Route A, or consult the official channel in section 4 of `ai_generated_shots.md`.
- Before spending money, confirm the estimated amount with the user (2.0 720p about US$0.30/second; for 480p prices go by the fal page).

### Step 6: join back and lay the original audio

```
python scripts/angle_merge.py <segments.json> <output.mp4> [--keep-original 3] [--size 1920x1080]
```
- Segments are joined back in time order; when a generated clip is shorter than needed, **freeze the last frame to fill it**; segments with `generated` left empty or listed in `--keep-original` use the original picture.
- The picture is uniformly scaled and cropped to the original resolution (or `--size`).
- **The sound is always the whole original track**, so lip shapes and motion line up. Do not let AI generate sound, since each segment would sound different.
- It also outputs `<output>_check.jpg`: top row the original, bottom row the output, one frame at the middle of each segment, for checking whether timing has slipped.
- The output file must not be the same as an input file (the script refuses). After joining, play it through once and see whether the lips match.

## 3. Failure lookup

| What you see | Cause | Fix |
|---|---|---|
| The result has almost the same angle as the original | The new angle is too similar to the original, or the prompt told it to copy exactly | Switch to template B; change both height and distance a lot; state "This is NOT <original angle>"; show only one person in this segment, with the other completely out of frame |
| A person is speaking but the mouth does not move | The new angle shows only half a face | Put the face and mouth fully in frame, or move the whole person out of the frame |
| The face turns into someone else | No person photo was given | One front-facing photo per person, and write "@Image1 defines only X's face" |
| People's facing directions get scrambled | The prompt did not say who is where in the frame | Write what goes top, bottom, left and right, and which way they face |
| The action differs slightly from the original | Normal, similarity is about 90-95% | Barely noticeable after laying back the original audio |
| It does not land on the first try | Normal | The same segment usually needs 2-3 tries |
| fal returns 422 content_policy_violation | Real-face review | Do not resend; switch to Route A |

## 4. Combining with other work

- In travel videos, fixed-camera phone clips (talking at a table or in front of a stall) can use this method; 360 clips always use flat reframing.
- MV: a fixed-camera singing recording can be made into a multi-angle version; since it involves the person's own face, use Route A.
