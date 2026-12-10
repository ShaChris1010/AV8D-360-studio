# Music, sound effects and audio processing

## What Studio offers

| Item | Where | Notes |
|---|---|---|
| Music library | Project editing mode -> Music tab -> Music Library (online), My Collection, My Downloads | Tracks download on demand. Preview before adding. |
| Own music | Music tab -> import | MP3 or WAV. |
| Extract audio from video | Music tab (Studio >= 5.9.8) | From MP4 / MOV / INSV / LRV / PRX, video up to 15 min. |
| Sound effects | Music tab, sound-effect section (seen in 6.0.x; not mentioned in official docs) | Thumbnail = preview button; drag by the **name label**. On an empty lane `+` places the effect at the playhead; music is always appended after the lane's last item; nothing can be layered. |
| Clip audio | Volume button left of the video track mutes camera audio; Separate / Restore Audio detaches it | |
| Audio panel | Select an audio item -> Audio (top right) | Volume, Fade in, Fade out ("Basic adjustments"); type seconds and press **Enter** (Tab does not commit). The fade was set successfully (a fade marker appears on the clip edge), but its curve could not be isolated from the original sound in an export: **not measured**. |
| Processing (media editing mode) | Audio settings | Wind Reduction (Auto / strong / weak / smart), Noise Reduction, Voice Focus, Direction Focus (heard only after export), Ambisonic 360 audio for 360 exports, Audio Calibration. |

**One audio lane.** In 6.0.x the timeline holds music and sound effects on a single lane, so a whoosh cannot sit on top of the music inside Studio (spot-tested on 6.0.8: dropping a second item on an occupied spot is refused, "not enough room on the track"). Music added with `+` goes after the last item and, if it runs past the last video clip, **lengthens the project** (one test went from 1:11 to 2:18 on the timeline): trim the music or the project afterwards. A short silence (about -66 to -74 dB) was measured at the join between two audio items in an export. Library catalogues: music categories are Latest, Hot songs, Travel, VLOG, Sports, Racing, Healing, Pop, Cheerful, Beat-sync, Cool and Sound effects; 123 sound effects listed (ambience, voices and crowds, UI and tech, action and vehicles, eating and drinking, animals) with lengths from under 1 s to about 1 min; names are zh-CN and not in the string files. Layer SFX after export with `scripts/post_audio.py` (see `post_ffmpeg.md`). Newer builds may add lanes; check the timeline before planning around the limit.

## Licensing (read before choosing music)

The Insta360 Studio User Service Agreement (v3.0, effective 2 January 2025, clause 4.5) says music, video, images and other material obtained through Studio are for **personal, non-commercial use**; commercial or profit-making use needs Insta360's prior written permission. Insta360 marketing calls the songs "free to use" - free of charge is not a commercial licence.

| Destination | Studio music / SFX |
|---|---|
| Personal share, non-monetized | Allowed by the terms. |
| Monetized YouTube, sponsored post, brand or shop promo, client work | Do not use. Import a track the user holds a commercial licence for (YouTube Audio Library, a paid library, their own composition). |
| Unknown | Ask the user before choosing. |

Insta360 publishes nothing about Content ID registration of its tracks; never promise that a video will not be claimed.

## Sound-design vocabulary for edits

| Visual event | Sound | Placement | Level (relative to the music peak) |
|---|---|---|---|
| Whip pan / spin transition | whoosh / swish | peak of the whoosh on the cut frame; starts 4-8 frames earlier | -6 to -10 dB |
| Crash zoom / YoYo zoom | short impact or "zoom" riser into a hit | hit on the tightest frame | -6 dB |
| Speed ramp into slow motion | riser, then drop or low boom | boom on the first slow frame | -8 dB |
| Hyperlapse burst | rising whoosh or tape speed-up | under the whole burst | -10 dB |
| Freeze frame | camera shutter click | on the frozen frame | -8 dB |
| Reverse | tape rewind | under the reversed span | -10 dB |
| Tiny-planet intro/outro | airy swoosh or chime | with the projection change | -10 dB |
| Text pop-in | soft pop / click | on the first frame of the text | -14 dB |
| Hard cut on the beat | none (the beat is the sound) | | |

Rules:
- Sound effects support a visual event; never add one with nothing on screen to justify it. Two or three per 15 s in an energetic short is already a lot; long-form uses far fewer.
- Lead the visual by a few frames (sound slightly early reads as "in sync").
- Duck the music under speech and around big SFX: **8-10 dB under on-camera speech (house rule C10; about 6-8 dB is enough around a big SFX)**; `post_audio.py` lowers the video's own audio by `--music-duck-db` (default -8 dB) while any cue plays. Normalize SFX files to about -1 dBFS before mixing and check the `cue_levels` / `warnings` it reports (`post_ffmpeg.md`).
- Final loudness for web platforms: about -14 LUFS integrated, true peak <= -1 dBTP (`post_audio.py` targets -14 LUFS / -1.5 dBTP by default).
- Let music end on a phrase or fade out over 1-3 s; do not chop it mid-bar.
- For 360 deliverables with Ambisonic (spatial) audio: `post_audio.py` mixes down to stereo (it warns), so either accept stereo or keep the Studio mix without post SFX. `post_fx.py` keeps all channels.

## Getting sound effects outside Studio

Use files the user owns or whose licence they have checked (CC0 or a royalty-free library that allows the intended use). Keep a `credits.txt` next to the project listing every non-original sound and its licence.

## Mix recipes from the directing grammar

Parameters measured in a reference 3D presentation's code and anime sequences (2026-11), or suggested values where marked; untested in Studio on both Windows and macOS (recipe level). Music: only tracks the user holds a licence for (Studio's library is non-commercial only, see Licensing).

| Recipe | Parameters | `post_audio.py` |
|---|---|---|
| Narration yields to the reveal | No speech during the reveal move; start 0.3-0.5 s after it lands (suggested). Music may drop out briefly, then re-enter on the big picture. | **Manual.** The script ducks only while an SFX cue plays, by a fixed step (`--music-duck-db`, default -8 dB, no attack or release ramps), and does not detect speech. Duck under narration with your own ffmpeg `volume=...:enable=` or `sidechaincompress`. |
| Music handoff by transition type (E = transition length) | Old track stops at 0.85E; an impact-type transition cuts it at 0.24E; the new track fades in from 1.1E. | **Manual.** A music file can be a cue (`t`, `gain_db`, `fade_out`), which covers the old track's fade-out and its start time; a fade-in must be pre-rendered into the file (`afade=t=in`). |
| Event pitch ladder | Each repeat of the same event sound is +0.07x in pitch (linear: 1.00, 1.07, 1.14...); from the 8th use a heavier sound. | **Manual** to render the pitched files (for example ffmpeg `asetrate` + `atempo`); then list them as ordinary cues with rising `t`. |
| Transition sweep | A band-pass sweep sound scheduled in proportion to the transition's progress. | **Manual** to make the file; place it as a cue (peak on the cut, see the table above). |
| Ambient bed follows camera speed | Faster move, brighter and louder bed; attack 0.12 s, release 0.4 s. | **Manual** (no envelope input). A static bed under the whole shot is the fallback. |

`post_audio.py` itself can do: place cues at `t` with `gain_db` and `fade_out`, lower the video's own audio by one fixed step while any cue plays, and normalize loudness. It cannot pitch-shift, crossfade, follow speech or follow picture speed.

## Speech, music handoff and loudness: standing rules

- **On-camera speech (C10).** Whenever someone talks to the camera (a companion, the user, a shopkeeper) the music drops 8-10 dB under that span (a duck, not silence) and the speech sits about 8-10 LU above the music. Duck starts 0.4 s before the first word and recovers within 0.8 s after the last. The duck covers only the speech (an interjection such as a single "oh" does not count, and a duck over a whole clip that also masks a drum entrance is a defect). Find the span from cut points plus a 0.1 s volume curve; in noisy places Whisper hallucinates and its timestamps cannot be used. Sweep every shot with voice for the speech list; after adding a missed one, re-check that the out-point is not mid-sentence (the raised ambient reveals half sentences). Measure the stem difference (speech minus music) over each span and report it. `post_audio.py` ducks only while an SFX cue plays, so speech ducking is a manual ffmpeg `volume=...:enable=` or sidechain job (see the mix recipes above).
- **Cut after the last word.** A speaking shot ends 0.3-0.5 s after the last syllable even if it runs longer than the other shots.
- **Venue music.** Music playing in a shop or on a plane under the camera audio can trigger Content ID: lower that camera audio a further ~12 dB or cut it.
- **Highlight music (an opening teaser, C13).** Take the song's own fade (about 3.85 s), do not fade linearly in 1 s. While the cold open starts duck about 4 dB with a smoothstep in dB, finish with 0.6 s of equal-power fade to 0, and do not overlap the main music of the same song (harmony clash and a shifted beat grid). Measure the largest drop of momentary loudness (M) in any 1 s window; target at most 4 LU.
- **User-given cut points.** When the user marks music cut points by ear (the anchor is a lyric line), allow +-2 s calibration to the phrase boundary; if the user states fade seconds (for example 1.0 s each) use them as given.
- **Loudness (C23).** No `loudnorm` single pass or two-pass on a final mix or on any single stem, a voice-only track included. Measure (ebur128) -> fixed linear gain -> `alimiter` (`level=disabled`) -> measure again, up to 3 rounds; -14 LUFS and true peak at most -1.5 dBTP (-1 dBTP after AAC). Single-pass `loudnorm` is always dynamic and lifts quiet-section noise (+15 dB measured) - the signature is "hiss only when it is quiet"; two-pass `linear=true` silently falls back to dynamic when the true peak binds, flattening deliberate ducking. Predict it first: if `input_tp + (target - input_i) > -1.5`, go straight to `volume + alimiter`. Re-calibrate the `alimiter` limit per project (0.56, 0.6325, 0.79 and 0.7 have all been right for different material); speech has a crest factor of about 23 dB, so any gain on narration needs the limiter. End fades: `afade curve=exp` (a triangular curve often only reaches -8 dB at the end). `post_audio.py` follows this approach.
- **Order of operations for a speech-led mix (consistent with C23).** Fix the voice level first (measure, fixed gain, `alimiter`), and only then lay sound effects on top of it. Pushing an already-mixed track through any loudness stage afterwards drags a quiet effect up to the voice level (for example a short ringtone that was meant to sit under the speech). Measure the effect span separately and keep it a few LU below the voice. For the music bed: set it to about -24 LUFS first, drop it a further 9 dB over the speaking stretch (from shortly before the first word to shortly after the last, with 1 s fades at both ends), and after mixing apply only a limiter, no dynamic normalisation, because a dynamic stage would pull the music back up wherever there is no speech. Music that should wait for a scene (for example until a call is answered) starts its fade-in at that point, not at 0.
- **Music licensing rules of thumb.** No Studio or app library music or SFX in any delivered video (C09); user's own tracks, CC0, or a licence checked for the intended use. Keep a `credits.txt`.
- **AI-generated music and Content ID (H4).** A fully AI-generated ambient track can still be claimed by someone else's Content ID asset (one case: a 13 s match found within 30 minutes of a private upload). Before making a video public look at the platform's copyright tab; the Data API cannot see claims. Match the claimed span to the chapter list to find the track, mark it flagged in your library, rebuild without it; do not pitch- or speed-shift to hide a fingerprint. If the claim is a common ambient sample or several tracks hit, dispute with "I own the licence"; the claimant has 30 days to reply, and only a takedown notice turns it into a strike. Private upload is the cheapest time to find out.
- **Upload strategy (C26).** Upload privately as soon as a build finishes so platform review runs in parallel; reset quotas (image, video generation, model usage) do not roll over, so start generation when they reset.

- **Lengthening a generated track to fit the edit.** When the cut is longer than the song, insert beat-matched repeats instead of looping the end or stretching tempo. Beat-track the song (librosa), compute beat-synchronous chroma plus MFCC, and rank jumps of 2, 4 or 8 bars by the cosine similarity of the 4 beats on each side of the two boundaries (keep pairs above about 0.9 and with under 1 dB RMS difference). Build the bed as a list of source ranges joined by 40 ms equal-power crossfades. Put repeats before the climax to move it onto the intended picture (for example the reveal card), and inside the climax to cover added speech. Check every seam on a 0.1 s RMS curve, and land the song's natural ending within the last second before the film ends.
