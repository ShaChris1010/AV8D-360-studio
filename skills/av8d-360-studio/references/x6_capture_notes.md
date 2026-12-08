# Insta360 X6 specs, shooting and editing tips, programmatic 360 processing

> Compiled from three sub-agent investigations (2026-10-09) and later hands-on verification. Tags: [official] official, [community] community, [inferred] inference, [tested] measured, "not checked word for word" = only seen through a WebFetch summary. The YouTube parts were paraphrased after reading the full auto-captions; the creator name and public video URL are in parentheses (they can be cited directly).
> This file corresponds to the R360 and SEL entries of the technique catalog `techniques_catalog.md`; failures and countermeasures are in `failure_modes.md`; ffmpeg reframing and metadata details are in `ffmpeg_pitfalls.md`; Studio operation is in `operation_playbook.md`. Specific cases (trips, clip numbers, user feedback, machine paths) have been removed; the originals are kept in the maintainer's private notes (not included).

## 1. X6 specs and new features (official launch post https://www.insta360.com/blog/insta360-x6-launch.html , checked against the original page with curl)
- Announced 2026-08-12, from US$699.99. Dual Sony 1/1.1-inch square sensors, 33% larger in area than the X5.
- 360 recording is native 8K50; also 8K30/25/24, 6K60, 4K100 (shown by Ben Claremont, not checked word for word). Maximum 7680x3840@50, H.265, up to 360Mbps [official specs].
- Single-lens 5K60 (132 deg); Flat mode up to 170 deg wide (5K30).
- InstaFrame 2.0: in-camera tracking that outputs a 4K flat video directly.
- In-camera Dolby Vision, 10-bit, i-Log. Low-light mode has two extra ambient light sensors to resist flicker.
- AI Director: while charging, the camera auto-cuts the day's highlights and pushes them to the phone. Auto Edit 2.0: one-tap framing, camera moves, cutting, music and transitions. Moments Pro: cloud themed edits (currently only 1080p output).
- Wind-resistant 360 microphone (motorcycle tuning), Intelligent Audio Mode, can connect two Mic Air/Mic Pro at once.
- 2600mAh, about 140 minutes at 8K30; 80% charge in 24 minutes. IP68 waterproof to 20 m. 47GB of usable built-in storage. Replaceable lenses.
- Gestures, voice control, pre-recording, automatic switch to PureVideo at dusk (Jordan Hetrick https://youtu.be/aFDPzSwWRPg ).
- Reviews: after reframing the real quality is about 4K (Outside, not checked word for word); the built-in microphone is unsuitable for speech (Engadget, not checked word for word); the app crashes during long shoots (TechRadar, not checked word for word).
- The spec page does not list GPS [inferred: possibly via the app or an accessory].

## 2. Shooting tips (YouTubers)
1. For walking selfies hold the extended pole at knee height, like walking a dog; framing can use a narrower FOV with less distortion (Brandon Li https://youtu.be/DMIZ6KYBdOo ).
2. When shooting upward, rotate the stitch line to a part of the sky with little detail; moving in the opposite direction adds energy (same).
3. Light from the side-rear creates an outline so the person does not blur into a sharp background (same).
4. Put the subject squarely in front of one of the lenses, away from the stitch line (Eat Sleep 360 https://youtu.be/WUazdE4dsVo ).
5. The hand pulling the suitcase also holds the invisible pole; on a plane put the camera against the window (Learn Online Video https://youtu.be/1AGFh_4aiDY ).
6. At each location shoot once in each of 3 styles; each clip 5-15 seconds, at most 30 seconds (Ben Claremont https://youtu.be/VgxkCkBr_-I ).
7. Keep the camera on the pole in the bag at all times and shoot whenever you see something (same).
8. Passive method: record one walk, then edit out five kinds of shots afterwards: selfie, POV, tiny planet, tracking and detail; walk up close to important objects instead of enlarging them afterwards (Eat Sleep 360 https://youtu.be/Vi7LiTg2t7c ).
9. Pole over the shoulder pointing backward = third-person GTA view; for the top-down view put the pole directly above the head (Lincolas https://youtu.be/LqU9RofWrfY ).
10. Mount a fixed camera lower than feels intuitive; flipping the camera from over the head to behind the shoulder = a transition with no cut (Levi Allen https://youtu.be/0FT77LC38Uw ).
11. Think of the climax shot first, then shoot the "before" and "after"; for each action also shoot bystanders' reactions (Brandon Li https://youtu.be/oCTjxk33juo ).
12. For night shooting use PureVideo with EV -0.3 or lower (Eat Sleep 360; Learn Online Video used -3).
13. Use auto exposure for selfies; manual for landscapes or high contrast; use Adaptive Tone when the light will change (Brandon Li).
14. For time-lapse set the shutter to half the interval, and add ND for motion blur (Brandon Li).
15. For Hyperlapse record normal 360 and speed it up afterwards, which is steadier than TimeShift; for slow motion use 8K50 or 6K60 (Ben Claremont https://youtu.be/JX_xnbh96S0 ).
16. InstaFrame can record an 8K 360 backup at the same time, but it runs hotter and needs a fast card (same).
17. Use Loop recording when waiting for a particular moment (same).
18. When speaking, turn the side with the wind muff toward yourself; turn on dual-track backup for a Bluetooth mic (Eat Sleep 360).
19. Use the officially recommended cards (such as SanDisk Extreme Pro), smaller capacity rather than larger; turn on "long press to cancel recording" (same).
20. After landing, first change anti-flicker to the local frequency; put the invisible pole in checked luggage; bring spare lenses; back up every night; slow down file deletion to avoid selecting everything by mistake (Jordan Hetrick https://youtu.be/Wud2M9Wa8wI ).

## 3. Editing tips (YouTubers)
21. Manual keyframes on the phone work best: trim head and tail first, then adjust speed, and last set 2-3 keyframes; export at 4K (Ben Claremont https://youtu.be/VgxkCkBr_-I ).
22. Five time-saving ways to frame: AI Frame, fixed direction, live-recorded camera moves, Deep Track, Auto Keyframe (Ben Claremont https://youtu.be/Am_WDXe4YDA ).
23. Studio V6: set the aspect ratio first; use Direction Lock for yourself and Deep Track when shake is large; keyframe transition smooth dissolve; Hyperlapse about 16x; choose AI for stitching; if a lens guard/ND/dive housing is used, declare it in the software; Motion ND adds motion blur; Color Plus is one-tap grading; export 4K H.265 (Ben Claremont https://youtu.be/CsnhotrFgxo ).
24. Best360's real-world recipes from a tropical-country shoot: upward shot on railway tracks with Linear to MegaView; TimeShift in segments 16->1->32x plus Motion ND; a coastal 11K time-lapse at a 5-second interval for at least 15 minutes; barrel-rolling 360 deg through a cave; tracked subject on the left third line; toss at 0.25x plus tiny planet; single-shot bar scene in PureVideo 4K30 near the light; bullet time circling the head 6 times (https://youtu.be/L3B7jdBk1Ws ).
25. In Resolve use KartaVR reframe with only two keyframes at head and tail plus easing; turn on Direction Lock for a pushcart time-lapse (Brandon Li).
26. Frame multiple clips individually first and then join them, with unified transitions; export 4K at the highest bitrate (Insta360 Tutorials https://youtu.be/4Pu425cBvdg ).
27. Auto Edit 2.0 offers the most control; AI Director starts only after charging to 80% (MountMedia https://youtu.be/uu1UNkbGzbI ).
28. i-Log needs grading, and the official LUT can be applied; use EV -0.3 for standard/Dolby Vision (RobHK https://youtu.be/Z5KM4CXBuG8 ).
29. Shooting the same location once by day and once at night = a day-to-night transition; add sound effects when cutting (Learn Online Video).
30. Time-lapse, Hyperlapse, tiny planet and FlashCut templates auto-sync to the beat (official Creator Guide, not checked word for word).

## 4. Common mistakes
- Leaving it recording for hours on end, with too much to cut.
- Thinking you are in 360 mode when you are actually in single-lens mode.
- Fingerprints or water drops on the lens, which become big blotches after reframing and zooming.
- Stitch line facing the face; bitrate not set to High; output in H.264 (Robin Hannevig https://youtu.be/HVd7gzdaoDs ).
- Not running stitching calibration after changing a lens or dropping the camera.
- With i-Log on throughout, AI Director does not produce a daily vlog; with i-Log on, InstaFrame cannot record a 360 backup at the same time (RobHK).
- Too many keyframes and too much tiny planet, which makes viewers dizzy.

## 5. Especially useful in the humid tropics of Southeast Asia (one humid-tropics destination as the example)
1. Check the destination's mains frequency (50 Hz or 60 Hz, which may differ from your local one): after landing set anti-flicker to match it (for example 50 Hz) so night-market lights and signs do not flicker.
2. Riding a motorcycle: one lens facing the rider, one facing forward, with the seams at the sides; first preview height and distance in the app (Robin Hannevig).
3. On a motorcycle lock the white balance at 5000-5500K, with EV -0.3 to protect the sky (same).
4. On the rear seat, shoot the GTA view with a selfie stick over the shoulder pointing back; the camera and pole in a straight line makes it invisible (Lincolas).
5. Engine audio pickup must be installed in a specific way; do not try a new camera under the vehicle first (Chaseontwowheels https://youtu.be/ItWgMBvIEZY ).
6. Night markets: PureVideo or automatic PureVideo, close to the light, with the camera close to the mouth when speaking.
7. Heat: avoid long recordings in direct sun without wind, do not record while charging; if it overheats put it in the shade, do not dunk it in water; drop to 5.7K30 to reduce heat (official manual, not checked word for word).
8. Humidity: if fog forms inside the lens guard, let it rest 5-10 minutes or blow cool air; let the camera adapt to the temperature before leaving an air-conditioned room; in rain do not fit the lens guard, since the bare camera is waterproof to 20 m (official manual, not checked word for word).
9. On a boat: clamp to the railing and extend the pole for time-lapse (Best360).
10. Every night back at the hotel: download the footage, cut a short video first, and note what you want to shoot; if you want to use AI Director, do not shoot everything in i-Log.
Not found: destination-specific rules on mounting cameras on motorcycles, X6 tropical overheating tests, first-hand Reddit content. Most of the videos are sponsored by Insta360.

## 6. Technical: processing 360 footage programmatically
- **Files**: each clip is one `VID_..._00_XXX.insv` (dual lens = two video tracks in one file) plus a low-resolution proxy `LRV_...`; on the SD card in `DCIM/Camera01` [official https://onlinemanual.insta360.com/x6/en-us/operating-tutorials/storage/fileformat ]. An INSP photo is essentially a JPEG.
- **Metadata**: exiftool (13.59 tested) can read the Insta360 trailer: serial number, model, gyro, accelerometer, exposure, timestamps, GPS; add `-ee`, since by default it reads only the first 20000 gyro records. The community uses `exiftool -api LargeFileSupport -ee -G3 file.insv`. Whether the X6's new record types are supported is yet to be tested.
- **Insta360 Studio Windows 6.0.6** (2026-09-30, X6 supported since 6.0.2): **no command line**. Batch export relies on the GUI export queue. Exports MP4/MOV/JPG/DNG/INSV, H.264/H.265/ProRes 422; can output 360 equirect or a reframed flat video. The official compatibility list for Auto Frame and Deep Track goes only up to the X5; Deep Track was tested on 2026-11-09 to work on X6 8K 360 (clips carrying in-camera framing data must first go through "Delete View Data"; a 2026-12-04 Mac check kept the target near the centre, with only a small view change; large turns untested), while Auto Frame is still unverified. Hardware requirements Win10/11, 16GB RAM, GTX 1660 or better. There are also Premiere/Resolve reframe plugins.
- **Media SDK**: fill in the form at https://www.insta360.com/sdk/apply, individual users are selectable, with an email reply in about 3 working days; EULA 3.1 forbids disassembly and imitating Insta360 software features. Windows version 3.1.3. It can stitch equirect (optflow/dynamicstitch/aistitch), FlowState stabilization, direction lock and denoise; **it does no reframing**. It ships a CLI example:
  `MediaSDKTest.exe -inputs in.insv -output out.mp4 -stitch_type aistitch -output_size 7680x3840 -bitrate 142000000 -enable_h265_encoder -enable_flowstate -enable_directionlock` (needs a CUDA GPU).
- Gyroflow does not support the X series; self-stitching with ffmpeg `v360=dfisheye` has obvious seams and is not recommended.
- **Reframe**: ffmpeg v360's yaw/pitch/roll/h_fov can be changed over time with sendcmd; **`reset_rot=1` is required for absolute angles**, otherwise each command stacks relative to the last. [Tested, 6 GB laptop GPU, CPU v360 plus cuda decode plus nvenc, composited picture] 4K equirect fixed view 1.59x, changing once per second 1.4x, changing every frame 0.35x; 8K 0.91x/0.81x/0.30x respectively. Issue a command every 0.2-0.5 s, or fix the view per segment and then concat. 8K reframed at 90 deg leaves about 1080p-2.7K of detail.
- **Automatic clip selection and tracking**: officially only through the GUI. Open-source combination [inferred]: score on the LRV with PySceneDetect plus volume peaks plus motion amount; YOLO plus ByteTrack tracking people on equirect, converting pixels to smoothed yaw/pitch fed to v360; use the gyro to find violent motion or still stretches.
- **Capacity**: the 360Mbps cap is about 162GB/hour; 8K30 at about 180Mbps is about 81GB/hour; 8K equirect intermediates are about 64GB/hour.
- Suggested workflow: copy -> build an index with exiftool/ffprobe -> Claude asks back about direction -> rough selection on the LRV plus user confirmation -> stitch (SDK automatic, or manual through the Studio export queue in 1-2 minutes) -> v360 reframe -> assemble music and subtitles with NVENC output.

## 7. Practices reusable from existing collage-style projects (general)

- Reusable pipeline parts: moving and inventorying footage, per-file tagging (dispatch several agents to look at thumbnails to produce labels and then merge), music energy analysis and segment cutting, clip extraction, a beat-effects library (paper texture, Polaroid, torn-edge title cards, stickers, handwriting, receipt cards, programmatic sound effects, loudness). Place-name coordinates, storyboard tables and receipt amounts are hard-coded to a project and must not be reused.
- User feedback (general): group photos first, 1-2 personal photos in the whole video; remove photos with no people; fast pace, similar photos flipped in 1 beat; plenty of video; the end-of-video expense receipt card counts only out-of-pocket costs; do not blur faces and license plates; remove local-language text from the picture; do not write what the user already knows.
- Settled style: collage paper feel plus big contrast-color English place names plus torn-edge title cards plus Polaroid pop-in entrances plus beat-matched fast cuts plus a receipt ending.
- Landmines: HEIC Exif offsets, `alimiter` needs `level=false`, precise seek needs an all-intra intermediate, videos >50 MB failing to upload through CDP fall back to a phone version, missing glyphs in foreign scripts.
- Not done: a landscape 8-minute long video (three-act template); cut-out sticker portraits, stop-motion micro-jitter, text-behind-subject.

## 8. Proxy files and rotation (verified on real devices)

- The LRV of a flat clip is 1280x720; the LRV of a 360 clip is dual fisheye, 1920x960 or 2048x1024 (confirm by grabbing a frame).
- Some flat clips have no LRV of their own (a 360 file with the same number exists, and the LRV belongs to that 360 file): use the original clip for thumbnails.
- For flat clips with rotation metadata (+/-90, -180): the rotation data does not match the picture, and the raw pixels are already an upright landscape frame. Always add `-noautorotate` to read the raw pixels. "Auto-rotate plus transpose" just cancels the correction, and at +/-180 the auto-rotation actually turns the picture upside down. Do not check orientation with jpg/png (they get auto-rotated again when read back); grab frames as ppm/rawvideo, which carry no orientation tag. If the thumbnail script uses the default auto-rotation, these few thumbnails come out rotated wrongly, and `-noautorotate` is needed.
- If you want to back up the analysis folder on the camera card (`MISC/.analysis`), put it outside the footage folder, not inside the footage directory: the inventory script does not exclude it and collects the daily cover pngs inside as photos, stretching the shooting time range wrongly.
- Whole-card copy: first compare file sizes one by one, then spot-check a few files with SHA-256, and afterwards read only the copy; putting the SD card in a card reader is preferable to connecting the camera over USB (no camera battery drain, no worry about disconnection midway); if the camera connects over MTP with no drive letter, pulling the card is the only way; do not format the card until the final cut is settled and the user confirms.
- Inventorying shooting time: the X6's video QuickTime time is UTC (photo EXIF is already local time), so even if the camera is set to local time you still must supply the local time offset, and not use `--tz 0`; the time in file names is the camera clock and may differ from the inventory result by 1 hour (the camera clock probably still showed the departure place's time); grab one clip first to check.
- Studio 6.0.8 export: for 29.97p 360 clips longer than about 10 seconds, about 2.98 seconds is eaten at each end (4.2-second clips and 50p clips are not affected); the `-clipN` numbering of "multiple independent clips" export follows timeline order; before using original clip times, align them first by audio cross-correlation. See `operation_playbook.md` and `formats_export.md`.
- Deep Track works on X6 8K 360 (clips carrying in-camera framing data must first go through "Delete View Data"; a 2026-12-04 Mac check kept the target near the centre, with only a small view change; large turns untested), while Auto Frame is still unverified. The desktop Studio has no AI Director or any one-tap automatic edit.
- The bearing of a FlowState-stabilized panorama differs from LRV coordinates by 130-180 deg and varies per clip and per second (the equirect bearing of a FlowState export turns smoothly with the direction of travel, and the person holding the pole is not necessarily directly in front): LRV angles cannot be applied directly and must be re-detected on the stabilized panorama (YOLO to find people/food, plus converting old angles into hints through frame correlation matching).
