# Narrated story series: general method

Turning a folk tale, legend or historical episode into a series told by a narrator over AI-generated stills, an original score and burned-in subtitles. This file holds only the general method and its pitfalls; if an optional private layer is installed in this skill's folder, follow its routing before starting: its rules add to this file and take priority over it.

The house rules (`house_rules.md`) apply throughout: narration and subtitles use the global push-back chain (C17), final-mix loudness (C23), one original file and private uploads only (C22), and the question about leftover intermediates once the task is done (C21).

## 1. Agree the size first

| | Multi-part (suggested default) | Short trilogy | Single long video |
|---|---|---|---|
| Form | One long narrative split by chapter into parts one, two and three | Three vertical shorts (beginning, middle, end) | One long video, not split |
| Format | Landscape 16:9, 1920x1080 | Vertical 1080x1920 | Landscape 16:9, 1920x1080 |
| Length each | About 9-12 min | About 60-80 s | About 30 min |
| Beats | About 300-450 beats in 10-14 chapters | 48 beats (16 per short) | About 300-450 beats |
| Picture | Stills with a slow push-in plus stock-library video inserts | Stills with a slow push-in | Same as multi-part |

- Rule of thumb: one beat is about 3.9 s, so 30 minutes is about 440 beats.
- If the user did not say which size and you cannot tell, ask once; decide the remaining production details yourself.
- At scale (hundreds of images) image generation hits daily quotas and assembly takes long: plan batches across days from the start.

## 2. Pipeline order

1. **Research**: verify the documented history or the most widely told version of the story (names, places, era, ending, key events). Invent nothing. When a legend has several versions, use the most common one.
2. **Story structure**: set the three acts and the chapters (section 3).
3. **Script**: one narration line per beat. Dialect narration gets a paired Mandarin line for the subtitle (same meaning, wording may differ).
4. **Storyboard**: one image prompt per beat, aligned with the narration line of the same index; every recurring character gets a fixed text description (section 6).
5. **Score plan**: one per story, in a style clearly different from earlier stories (section 7).
6. **Generate narration** (section 5).
7. **Generate images and score**: the two can run in parallel.
8. **Check the score**: metadata and length; fix it if too short (section 7).
9. **Fill missing images, remove watermarks.**
10. **Assemble**: beat clips -> chapters -> episodes (sections 4 and 8).
11. **QA**: grab frames to check character consistency, legible subtitles, clean watermark removal and no gore; measure zero narration overlap and loudness.
12. **Deliver**: a clickable local path; wait for the user's acceptance.
13. **Upload**: only after approval, always private (section 9).

Browser automation (web-based image and music generation) uses a dedicated automation browser profile that is closed as soon as the job is done; never touch the user's everyday browser.

## 3. Story structure formula

A single ghost story or legend rarely carries a long video. The reliable frame is **umbrella folklore x famous case**:

- **Spine = umbrella folklore**: a larger body of folk belief (a family of mountain spirits, a kind of worship) supplies depth.
- **Hook = famous case**: the best-known incident in shared public memory is the trigger.
- **Three acts**: (1) origin of the legend (what it is, where the imagery comes from) -> (2) the key event (the best-known "appearance" and its witnesses; anonymize the people involved) -> (3) the explanation and close.
- **Three required elements** so the piece has substance and is not only a scare: a scientific explanation (hypothermia, getting lost, hallucination and the like), an anthropological view (what collective psychology the belief reflects), and a moral close (respect for nature and for life, not promotion of superstition; put the same disclaimer in the description).

Sensitive events (torture, execution, suicide, sexual coercion and the like) are always implied through silhouettes, empty space or symbolic objects (a fallen hairpin, a snuffed candle, an empty chair); the narration passes over them as "cruelty and injustice", and image prompts add `non-gory`.

If the opening hook ties into current news involving a living person: only express doubt, never name them and never make an accusation a court has not ruled on. Pictures use backs, crowds and symbolic objects, with no recognizable face, full shop or organization names or readable text; the narration ends the hook with a line reminding viewers that the story is legend and worth checking for themselves, then moves on.

## 4. Multi-part split and chapter alignment

- **Do not cut the long video at the chapter timestamps in the platform description.** Those times are approximate and `ffmpeg -ss` lands mid-sentence.
- **Instead**: during assembly save each chapter as its own file (chapter card, content, narration, subtitles, score, one encoding), then group chapters and `concat` with `-c copy`: exact chapter alignment, every episode opens on a chapter card, done in seconds, no quality loss.
- **Grouping**: balance the durations and follow the three acts (part one sets up, part two develops, part three resolves).
- Keep the chapter files after the long video is done; splitting episodes and cutting teasers depend on them.
- **Lengthening a finished short version**: only append new beats at the end and keep the old beats' images and audio; chapter ranges may be non-contiguous (beat index is not play order), which avoids regenerating images.
- If the narration list and the subtitle list are separate data, resync them every time beats are added or removed, or assembly fails halfway with an index error.

## 5. Narration (TTS)

- Details and per-vendor pitfalls: `voiceover_subtitles.md` (dialect TTS in section 2.2, the global push-back chain in section 1).
- Dialect narration must be colloquial and natural; written-register or rare characters are mispronounced. Avoid rare characters, romanization mixed into a character sentence and onomatopoeia spelled in Latin letters; rewrite them with common characters or a description.
- Feed the TTS the dialect characters; subtitles use Mandarin.
- Keep brand names and English abbreviations out of the dialect narration (they get mispronounced); show them as on-screen text.
- A free public TTS service has no SLA: throttle at least 1 s between lines, retry per line, skip lines that already exist so a run can resume, and compare hashes to catch fake content (different lines returning identical audio). When the service is down, stop and wait; do not hammer it.
- Raw levels of different engines can differ by about 10 dB: measure after synthesis, then apply a fixed gain.

## 6. AI-generated stills

- **Character consistency comes from a text description**: each recurring character gets a fixed English description (face, clothing, distinguishing features, plus "Keep his face and attire identical") added to every prompt in which the character appears. **Do not upload reference images**: the model copies their composition. When several characters share a frame, chain their descriptions.
- **Soft refusals** (a timeout with no image and no error): abstract compositions, naming real people or deity statues, and some sensitive occupations get blocked; rewrite as a concrete, neutral scene.
- **Daily quota**: generating hundreds of images in a day gets throttled; the symptom is a run of failures at the end that rewriting the prompt does not fix. Wait for the quota to recover and fill in batches; do not hammer. As a last resort, stand in a similar character-free atmosphere image and regenerate the real one once the quota is back.
- **Aspect ratio**: generate in the deliverable's orientation (vertical stills for a vertical film, landscape for landscape) and state the composition direction at the end of the prompt.
- **Watermark removal**: inpaint with a thin mask in the watermark's shape (a large disc mask leaves radial smears). The script must be idempotent: skip images that already have a backup, so adding new images does not reprocess and blur the old ones. The position is fixed within one batch but can drift between batches; spot-check before hard-coding coordinates.
- **Motion shots**: upgrade a few key beats to short AI video clips as B-roll, interleaved with the stills. Each clip is independent and characters change between clips, so do not expect continuity. See `ai_generated_shots.md`.
- When generating people, state the regional look that matches the story's setting.

## 7. Score

- **Generate a new score for every story**, in a style clearly different from earlier ones; all episodes of one story share one track and take different sections of it; **never reuse a track across stories**.
- **Check the metadata after generation**: the creation time must be today and the ID must be new. A generator's "new clip" detection has picked up older tracks already in the account library as if they were new.
- **Short tracks**: adding "at least 3 minutes long" to the style prompt helps a lot; if still too short, extend with `-stream_loop` (seams are hard to hear in ambient or dark styles). For a long video, loop the score under the whole film and keep ducking it.
- **Start offsets**: `section score start + section content seconds <= score length`, or the end of the section has no music.
- Encode mp3 at a constant bitrate (for example `-b:a 192k`); variable-bitrate mode has crashed the encoder.
- Licensing and Content ID handling: `audio_sfx_music.md`.

## 8. Assembly and editing

- **Push-in on stills**: use per-frame sub-pixel sampling (a perspective transform), not `zoompan`: `zoompan` jitters about 0.8 px per frame, the transform about 0.09 px; the cost is about twice the render time per beat.
- **Hard-cut `concat` inside a chapter**; do not chain hundreds of clips with `xfade`: that re-encodes cumulatively and grows quadratically (hours for a 30-minute film). Hard cuts suit documentary-style storytelling.
- **Resume and cache**: record a content fingerprint for every stage (beat clip, chapter join, subtitle burn, mix, chapter card, chapter file) and reuse unchanged outputs; write to a temporary file, then rename. An interrupted run leaves half-written files, so the skip check must detect them, or delete them and rerun.
- **Subtitle line breaks**: libass's automatic wrapping can push a comma to the start of a line. Break lines when generating the subtitles (per character for Chinese, per word for English, pulling line-start-forbidden punctuation back to the previous line), estimating width from font size and canvas.
- **Stock video inserts** (long videos): if a beat has a matching clip, use it, otherwise the still with a push-in. Put clips on dynamic scenes (chases, storms, crowds, waves) and AI stills on character close-ups. Clip rules: matching orientation, resolution at least the canvas, length at least the beat, no source used for more than one beat, download to a temporary file and verify it decodes before renaming.
- **News-reenactment style** (optional for strange-incident stories): the channel bug, ticker and headline bar are **cut in** only at specific passages (the opening bulletin, the media-frenzy passage, the reveal), never on screen the whole time, or the film gets crowded and loses the storytelling feel. Raise the subtitles first to make room for the bottom bar.
- **Vertical teaser from the long video**: take the strongest suspense passage, about 30-40 s, and fill a true vertical frame (a 9:16 crop with a moving window, or the whole picture scaled onto a black title card); no blurred-background fill (C03). Use the chapter's mixed file before subtitle burn plus its subtitle file, and re-lay the subtitles.
- `drawtext` fails to escape the colon in a drive-letter font path: copy the font into the working folder and use a relative path; feed Chinese through `textfile`, and avoid emoji.
- Long assemblies (tens of minutes or more) run as resumable background processes independent of the chat session, and check every child process's exit code so a failure is not mistaken for success.

## 9. Delivery, upload and cross-linking

- Deliver a local path for acceptance first; upload only after approval, always private, and the decision to publish is the user's.
- If the upload script has a global default privacy value, every metadata file states `"privacy": "private"` explicitly; after upload, check `status.privacyStatus` through the API instead of trusting the label the script prints.
- Upload large files with chunked resumable upload and backoff retries, one at a time. A "failed" upload may have succeeded: check whether the channel already has the video before re-uploading, to avoid duplicates.
- Edit an existing description with `videos().update(part="snippet")`, sending the complete snippet (title and category cannot be omitted); make batch appends idempotent.
- Use forward slashes for file paths in metadata to avoid JSON escape errors.
- **Funnel**:
  - Opening hook: "suspense line -> reveal line", taken from the start of chapter one of part one.
  - Each episode ends with a teaser for the next one and a subscribe call (vertical shorts have no native end screen, so rely on the burned-in call plus description links).
  - Series playlist: add only to existing playlists; never create one automatically.
  - The platform's native end screen cannot be set through the API; set it in the web studio on the first episode, then use "import from video" for the others. Add text links in the description too (visible on phones and when signed out).
  - Shorts lead to the long video; the long video's end screen leads to the playlist and subscribe, so traffic flows both ways.

## 10. Acceptance checklist

- [ ] Research sources and the chosen version are recorded; no invented names or dates.
- [ ] Frame grabs: consistent characters, legible subtitles, clean watermark removal, no gore.
- [ ] Zero narration overlap with gaps of at least 0.5 s (C17); subtitle window = actual narration window.
- [ ] Score metadata shows a fresh track created today; no track reused across stories; every section ends with music.
- [ ] Loudness measured per C23.
- [ ] Each episode of a multi-part series opens on a chapter card and no cut lands mid-sentence.
- [ ] Automation browser profiles are closed.
