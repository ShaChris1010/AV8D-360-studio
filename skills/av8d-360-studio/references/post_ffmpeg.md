# Post-processing with the bundled ffmpeg scripts

Use these only for what Studio cannot do. They never modify the input (an output path equal to the input is refused) and keep 360 metadata. All need ffmpeg and ffprobe (on PATH, or `AV8D_FFMPEG` / `AV8D_FFPROBE`, or `--ffmpeg` / `--ffprobe`). Add `--json` for machine-readable output. Exit codes: 0 = done and within target, 1 = done but a check failed (read the JSON), 2 = usage or input error.

## Order of operations

1. Export from Studio (flat or 360).
2. `post_fx.py` for reverse / freeze (re-encodes video).
3. `post_audio.py` for sound effects, music bed and loudness (copies video, re-encodes audio only).
4. `spatial_meta.py check` on the final file for 360 deliverables.
5. `qa_sheet.py` and `probe_media.py` on the final file.

Run `post_fx.py` before `post_audio.py`: a freeze inserts silence and shifts everything after it, so add music and SFX afterwards. If the music must run across a freeze, export from Studio with the music muted and add the music in step 3 as a cue at `t = 0`.

## post_fx.py - reverse and freeze

```
python scripts/post_fx.py reverse --in in.mp4 --out out.mp4 --start 4.0 --end 5.5
python scripts/post_fx.py freeze  --in in.mp4 --out out.mp4 --at 12.3 --dur 0.8
```

| Sub-command | Effect |
|---|---|
| `reverse` | Plays `start..end` backwards (video and audio); length unchanged. |
| `freeze` | Holds the frame at `--at` for `--dur` seconds (rounded to whole frames), with silence; the film gets `--dur` longer. |

Re-encodes video to match the source: H.264 stays H.264 (libx264), HEVC stays HEVC (libx265), 10-bit stays 10-bit, and pixel format, frame rate and color tags (including HLG) are kept; `--crf` (default 16) and `--preset` (default medium) control quality and speed. Audio keeps its channel count, so 4-channel spatial audio stays 4-channel. 8K 360 footage re-encodes slowly (about 10 s per second of video with `--preset ultrafast` on a desktop CPU); work on the shortest file that contains the edit.

## post_audio.py - sound effects, music bed, loudness

```
python scripts/post_audio.py --video in.mp4 --cues cues.json --out out.mp4
```

`cues.json` is a list; paths are relative to the cues file:

```json
[
  {"t": 0.0,  "file": "music.wav",  "gain_db": -4},
  {"t": 3.82, "file": "whoosh.wav", "gain_db": -8, "fade_out": 0.1},
  {"t": 9.10, "file": "hit.wav",    "gain_db": -6}
]
```

| Option | Default | Meaning |
|---|---|---|
| `--music-duck-db` | -8 | lowers the video's own audio while any cue plays |
| `--target-lufs` | -14 | integrated loudness of the result |
| `--true-peak` | -1.5 | true-peak ceiling (dBTP) |
| `--audio-bitrate` | 192k | AAC bitrate |

Behaviour: video stream is copied untouched; cues are mixed over the video's audio (or over silence if it has none); loudness is normalized in two passes and then corrected on the encoded AAC with gain and an oversampled limiter until it lands within 0.5 LU of the target under the peak ceiling. The result is measured independently with `ebur128`; `ok` is true only if integrated loudness is within +-1 LU and true peak is at or below the ceiling. Every cue must start inside the video.

**`ok` is about loudness only; it does not say a cue can be heard.** Normalize each SFX file to about -1 dBFS peak first (`ffmpeg -i in.wav -af volumedetect -f null -` shows `max_volume`; add the missing dB with `-af volume=NdB`), then set its level with `gain_db`. A quiet file plus a negative `gain_db` disappears while the ducking still lowers the video's audio, so the moment gets *quieter* (this happened in the acceptance run: a -18 dBFS whoosh at `gain_db -8`). The JSON lists `cue_levels` per cue - `peak_db` and `mean_db` after `gain_db`, and `bed_mean_db`, the video's audio under the cue after ducking - and `warnings` flags a cue that peaks below -20 dBFS or averages below the audio under it. Read `warnings` on every run, and listen to (or measure) the result around each cue time.

Limits: the output audio is mono or stereo. A source with more channels (spatial / ambisonic audio from a 360 export) is mixed down to stereo and the JSON `warnings` says so; if the 360 deliverable must keep spatial audio, skip `post_audio.py` for it.

## spatial_meta.py - 360 metadata

```
python scripts/spatial_meta.py check final.mp4 --require both
python scripts/spatial_meta.py inject in.mp4 --out out.mp4 --mode both --stereo mono
```

`check` decides from the MP4 boxes it reads itself (`--require any|v1|v2|both`) and also reports ffprobe's own reading (`ffprobe_native.spherical_mapping`) as a second, independent opinion; if the two disagree, trust neither and inspect the file. `inject` writes v1 (uuid XML) and/or v2 (`st3d` + `sv3d`) into the first video track of a new file; existing spherical boxes are replaced, not duplicated; works with `moov` at the start or the end; fragmented MP4 is refused. `post_fx.py` and `post_audio.py` call the same code automatically, so you only need `inject` for files made by other tools.

## Other one-liners

| Need | Command |
|---|---|
| Loudness check | `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -` |
| Prove a flash or transition was rendered (mean luma per frame; a flash shows as a spike) | `ffmpeg -ss 3 -t 2 -i out.mp4 -vf "scale=320:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=luma.txt" -f null -` then read `luma.txt`. A contact sheet alone cannot show a one-frame flash. |
| Flat preview of an equirect file | `python scripts/qa_sheet.py --input pano.mp4 --times 1,5,9 --equirect-preview 0,0,100 --out sheet.jpg` |
| Trim without re-encoding (measured with ffmpeg 8.1.1: drops both 360 v1 and v2 metadata; add `-strict unofficial` to keep v2; re-inject v1 + v2 after) | `ffmpeg -ss 10 -i in.mp4 -t 5 -c copy cut.mp4` |

## More post recipes (details in `ffmpeg_pitfalls.md`, written in Traditional Chinese)

These are not bundled scripts; they are measured ffmpeg recipes to reach for when Studio cannot do the job. Read the matching section of `ffmpeg_pitfalls.md` before using any of them.

| Need | Recipe in short | Section |
|---|---|---|
| Sharper reframed 360 shots (daytime, buildings or text, no faces) | Reframe with `v360` to near-native width (fov x 7680 / 360 px, 16:9), upscale x4 with Real-ESRGAN `realesr-general-x4v3` (always pass `-g 0` for the discrete GPU), add `hqdn3d=0:0:6:6` to calm flicker, scale to 3840. Gains are modest; faces turn waxy; keep per-shot yaw/pitch/fov in a JSON file or the shot cannot be redone | 5.3 |
| Replace a shot while narration, captions and music stay locked | New shot gets exactly the same frame count as the old one (`-frames:v N`, in-filter `trim`, assert equal `nb_read_frames`); borrow or give back frames inside the same segment; rebuild only the xfade chain that contains the swapped shot | 6.1 |
| Seamless looping background video | Image-to-video clips from one reference image, xfade 0.8 s, close the loop with a tail-over-head crossfade, GOP = whole unit, rate-controlled re-encode, then `-stream_loop -1 ... -c:v copy` against the audio (no `-vf`) | 6.2 |
| Steady slow push-in on a still photo | `perspective` with `eval=frame:interpolation=cubic` instead of `zoompan` (jitter 0.80 px -> 0.09 px) | 3.1 |
| Cutting video from mixed sources into one master | Normalize color tags on every segment, cut each segment to its own file, join with the concat demuxer `-c copy`; keep audio as one separate PCM track | 2.2, 2.3, 4 |
| Loudness without `loudnorm` surprises | Measure with `ebur128`, apply a fixed gain, limit with `alimiter` (`level=disabled`), measure again; target -14 LUFS, true peak -1.5 dBTP or lower | 4 |
