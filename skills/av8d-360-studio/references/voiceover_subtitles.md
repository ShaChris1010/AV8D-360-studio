# Narration, TTS and subtitle timing

> Scope: the timing chain shared by narration and subtitles, the facts and pitfalls of each TTS, word-level timestamps aligned to subtitles, subtitle line breaking, subtitle scheduling and entrance/exit. Technique entry IDs (TTS, CAP, QA) are in `techniques_catalog.md`; ffmpeg-level subtitle pitfalls (libass line breaking, drawtext) are in `ffmpeg_pitfalls.md`.
> Specific cases, file locations and where API keys are stored have been removed; the originals are kept in the maintainer's private notes (not included).

## 1. The global push-back chain for narration and subtitles

**Rule**: Multi-clip narration always follows `start[i] = max(anchor[i], end[i-1] + gap)`, with gap >= 0.5 s. The subtitle window = the actual narration window. **Before rendering, run the scheduling algorithm and assert programmatically that all pairs have zero overlap** (including the ASS event layer); rendering may start only after the assert passes.

**Why**: The root cause of one rejection (rejected after 1 minute of viewing) was that 18 narration clips were hard-placed on "each scene's start anchor"; after the scene lengths changed, two places of narration overlapped by 2.7 s and 1.24 s, and since the subtitles follow the narration window, the double lines overlapped in sync. Anchor-based placement fails after any change in a scene's duration; narration duration is a property of the audio and independent of picture structure, so alignment can only go one way (narration yields to the picture, pushed back clip by clip) and the two cannot be anchored independently.

Related pitfalls (`failure_modes.md`):

- FM-B13: transition length counted twice, so the later the narration the earlier it runs ahead of the picture (3 seconds cumulative). A segment uses only its own length, and the overlap is covered by extending the previous segment.
- FM-B14: a gap of 0.25 s, less than the recommended 0.5 s, and no programmatic zero-overlap assert. The global push-back chain was once written as `at = max(st+0.2, last_end+0.25)`, with too small a gap; add a zero-overlap assert (QA-07) and raise the gap to >=0.5 s.
- FM-A03: output timeline drift (spoken-word timestamps 1.3-2.6 s ahead of the file timeline): re-measure the output and then re-time (QA-11).
- Lay out the sound first and then fit the picture around it (TTS-03).

## 2. Facts and pitfalls of each TTS

### 2.1 Edge TTS (backup and audition)

- Generate sentence by sentence and record each sentence's seconds; an occasional `NoAudioReceived` needs built-in retries (5 times) and a **0-byte check**. A failure still leaves a 0-byte mp3, so the check must look at file size, not just whether the file exists.
- **All voices return 403** (`WSServerHandshakeError: 403`, the URL carries `Sec-MS-GEC-Version=1-143...`) = the package version is too old: Microsoft changes this authentication parameter periodically and old versions' requests get blocked. `pip install -U edge-tts` (7.2.8 -> 7.3.1) restores it immediately; interval retries and switching voices do nothing, and it is not rate limiting. Other projects that use edge-tts may break together on the same day, so when fixing one place check the other environments.
- **Second failure type: no 403 but slow and unstable (intermittent)**: at peak hours (local evening 20-21 h is slowest) each sentence waits about as long as the audio length (50 characters, 8-15 seconds) and often returns `NoAudioReceived`, while in the small hours it may recover to 0.6 seconds. When measuring slowness also record the failure rate. Splitting long sentences and synthesizing in parallel was actually worse (voiced ratio 2/8 versus 5/8 for the whole sentence) and was abandoned; solutions that do not depend on Microsoft are a front end that shows "text first, voice later", or a paid TTS. A new Microsoft Azure account may be blocked by risk control, which requires customer service for manual verification; switching accounts does not help.
- An alert text hard-coded as "please upgrade edge-tts" misleads: when you see `NoAudioReceived`, first check the log for `recovered`; if a retry of the same sentence succeeds it is an intermittent fault, with no need to upgrade or restart for it (restarting interrupts online use). Circuit-breaker recommendation: when it trips, still try 2 times at 120-second intervals as usual; push an upgrade only for `WSServerHandshakeError`.
- After deployment, pre-synthesis that trips the breaker after 2 consecutive `NoAudioReceived` ends the whole run, and the missing audio files stay silent: do not restart; start another process to fill in (reset the breaker before each sentence and then synthesize, retrying the missing ones in rotation; write files as `.part` then `os.replace`). Acceptance must count "how many of the added list exist in the cache", not just the log's n/total.
- **Word-level timestamps**: `edge_tts.Communicate(text, voice, boundary="WordBoundary")` emits WordBoundary events while streaming, with offset and duration in units of 100 ns; for Chinese it is word level, not character level (punctuation produces no cue).

### 2.2 Taiwanese Hokkien (Suisiann / Ithuan, free public service with no key)

- Listening A/B ruling: Suisiann is far better than Yating in quality and accuracy (Yating has mispronounced Hokkien written characters for years with no fix, and its voice list has not been updated since 2022), so narrated storytelling now uses Suisiann throughout; Yating's male voice `tai_male_1` is demoted to fallback.
- Phonetic notation: `POST https://hokbu.ithuan.tw/tau` (form `taibun` = Hokkien characters) -> `kiatko[0]["KIP"]` Tailo romanization (high quality, e.g. 虎姑婆 -> Hóo-koo-pô). Synthesis: `GET https://hapsing.ithuan.tw/bangtsam?taibun=<KIP>` -> the response body is the mp3. Wrong domains (nonexistent or 404): `hokkien.ithuan.tw`, `suisiann.ithuan.tw/bangtsam`.
- WARNING **feed only pure KIP**: feeding the "word-segmented" field (`characters|romanization`) gives 500 or **returns fake content** - measured: different sentences returned 25-second audio files with exactly the same byte count, caught only by md5 comparison (use md5 to guard against fake content). Avoid rare characters.
- WARNING Volume is about 10 dB lower than Yating, so always add gain after synthesis (+10 dB); the two engines can be mixed directly on the same narration track (Suisiann +10 dB and Yating 0 dB just match).
- No SLA: throttle >=1 s between sentences, retry per sentence, resume with skip-exists; when it is down, stop and wait and do not hammer it. Dialogue-type videos need about 1.5 s between sentences for the editor to cut sentences apart.
- Pitching a female voice down (`asetrate` 0.85) to fake a male voice was rejected after the user listened; do not try it again. **For a dialogue-type explainer video the user rejected the whole TTS after listening (neither Suisiann nor Yating works); dialogue characters must be voiced by real people**; TTS applies only to narrated storytelling. BreezyVoice-Taigi weights have not been released (tracking; if a male voice is released, evaluate it for the storyteller style); no major commercial vendor has Hokkien (surveyed 2026-07).

### 2.3 VOAI.ai

- **No Hokkien**: a real query of `/TTS/GetSpeaker` found 172 speaker entries (Classic 35 + Neo 69 + Sota+ 68) with zero Hokkien labels; the speaker fields are only `name/styles/age/gender/category/pov/tags` with no language field, and the only language-type style on the whole site is "English". Its positioning is highly realistic Taiwan-accented Mandarin. The vendor says the Hokkien model comes out in September - rerun GetSpeaker and re-evaluate then.
- API (docs `https://connect.voai.ai/doc-vocal/index.html`): base `https://connect.voai.ai`; authentication header **`x-api-key: <key>`** (not Bearer). `POST /TTS/Speech` simple synthesis, body `{version, text, speaker, style, speed, pitch_shift, style_weight, breath_pause}`, and the header additionally needs **`x-output-format`** (wav/pcm/mp3, required) and `x-sample-rate` (optional), **returning the binary audio bytes directly**. `POST /TTS/generate-voice` advanced (long text, supports `[:2]` seconds-pause tags); `GET /TTS/GetSpeaker` speaker list (`data.models[].speakers[]`); `GET /Key/Usage` checks quota (`data.total/current/expiration`).
- Parameter ranges: `speed` 0.5-1.5, `pitch_shift` -5 to 5, `style_weight` 0-1 (no effect on Neo), `breath_pause` 0-10 seconds. WARNING **The Neo model's sample-rate cap is 32000 Hz**, and a higher value returns an error (Classic defaults to 44100). WARNING **For Sota+ (the newest model) the free quota allows online listening only, no download**; use Neo to save to file.
- Pricing: 1 character = 1 credit, trial 20,000 credits; API top-up from about US$30 for 90,000 credits, credits do not expire. A long video's main narration once used a high-energy speaker style at speed 1.1, with the `tts` field holding the spoken form of numbers; credits are limited, so confirm before spending money. For a Mandarin version VOAI is a ready-made good choice (it has several 60-year-old male voices and 30-year-old female voices; list them with GetSpeaker).

### 2.4 Other TTS (rejected)

Calling Gemini 3.1 Flash TTS or ElevenLabs through a connector to produce narration: needs keys and payment, and VOAI plus Edge are enough (TTS-05).

## 3. Word-level timestamps aligned to subtitles (automatic timing)

- When synthesizing narration, collect word-level timestamps together with `boundary="WordBoundary"` and write them into each sentence's `words` = `[[word, start sec, end sec], ...]` (relative to the start of that sentence's audio, already converted to seconds). If there is a cache hit but the old file has no `words`: do not regenerate the audio, and subtitles fall back to character-count proportion; to backfill add `--backfill-words` (this overwrites that sentence's mp3).
- The sentence-splitting alignment tool does two things: `split_phrases` (split into short phrases at punctuation, protecting `Dr.`, `e.g.`, `U.S.`, `10:30`, `1,000.5`) and `align_phrases` (match a short phrase's start/end to cues; when it cannot match or there are no words it uses character-count proportion; guarantees monotonic, non-overlapping and not exceeding the audio length). Add `"auto_captions": true` (optionally `"caption_pos"`) to a narration item in the EDL to schedule subtitles automatically; off by default.
- Limits: punctuation pauses between short phrases are not filled with subtitles; when the cue text differs from the script it takes the proportion fallback, with lower accuracy.
- Engines: transcription with no lyric input now uses the NVIDIA Nemotron 3.5 Transcribe official API (SEL-14), falling back to faster-whisper when it is not listed; lyric alignment still uses stable-ts. CAP-09: drive the picture with the narration's character-level timestamps, transcribing only a small stretch at a time to avoid drift; CAP-07: transcribe again after cutting, with subtitle times derived from the output; CAP-16: no subtitles over silent stretches (guards against hallucination); CAP-08: store corrected proper nouns in a glossary.
- In noisy environments whisper hallucinates and its timestamps cannot be trusted: set the start and end of speech stretches from speech-band energy (every 0.1 s); whisper's per-word timestamps merge the silence at a sentence start into the first word.

**Re-recognizing an unclear passage**: cut just that range and run whisper.cpp again with `--prompt` listing the domain words and the script ("a specialist explains a technical topic, plus its key terms; Traditional Chinese"); one pass fixed a mis-heard technical term that the plain run got wrong. If the words are still unclear, the subtitle becomes a paraphrase: mark it as such and ask the user to confirm it at delivery.

## 4. Subtitle line breaking and layout

- The local ffmpeg's libass does not auto-break Chinese lines: when burning subtitles with `ass=`, a whole Chinese sentence runs off the frame. At vertical 1080 width with 54 px type it fills at about 16 characters; before writing the `.ass`, insert `\N` yourself (balanced line split: split into tokens at punctuation -> enumerate break points and take the one with the shortest longest line, preferring to break after sentence-ending periods). For details see `ffmpeg_pitfalls.md`.
- Subtitle auto line breaking, maximum character count, vertical safe zone, black outline (CAP-02); in vertical shorts keep text off the right-side buttons and the comment area below; text boxes must not cover a person's bounding box (CAP-04, QA-04).
- For Traditional Chinese fonts use local files (LXGW WenKai TC, Microsoft JhengHei); with no Chinese font installed the text burns in as boxes (FM-A11); on Mac the Chinese font Noto Sans CJK TC can be used.
- Subtitles and title cards overlaid as images with PIL do not go through libass and are not affected by the line-breaking problem, but you still have to control the character count per line yourself.
- Subtitle scheduling (CAP-24): a place name enters at a+0.6 s and stays until min(a+4.6, b+2.5); a monologue enters 0.3 s after the place name ends (at least a+0.8) and stays 4.4 s; an end point that falls within 0.7 s after a cut point is clamped to the cut point; fade in and out 0.6 s. Subtitle entrance/exit rotation (CAP-21): prepare several entrances and exits, change the set every sentence with adjacent ones never repeating; for a quiet-toned video rotate only among the gentle few. Speaker subtitles (CAP-22): a fixed font and color per person.
- A shot with speech is cut only after the words end: put the out-point about 0.3-0.5 seconds after the last word; sweep the whole video for the speech list, and after adding to the list re-check whether any out-point lands mid-sentence (FM-B46). The music starts ducking 0.4 s before speech and returns to the original volume within 0.8 s after it ends (AUD-16).

## 5. Writing the narration script

- The first sentence gives the topic plus a contrast, one main thread for the whole video, show with the picture instead of reporting with the mouth, curiosity loops (STR-03).
- Do not restate what the picture already shows, do not write what the user already knows; narration is not laid over dialogue or important on-location sound.
- During narration, sidechain the music down 12 dB, loudness -14 LUFS (AUD-02); do not put narration during a reveal camera move, and open the mouth only 0.3-0.5 seconds after it lands (AUD-18).
- Let the user choose the voice from audition samples; for engines with limited credits or quota, confirm before spending.
