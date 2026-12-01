# Compose Director — Lemo Pipeline

## When To Use

Final stage of `lemo`, after the `lemo_clip` checkpoint is approved. You render the
clip to a **silent visual master**, add the bundled post-render SFX, inspect the
result, and write the `render_report` and `final_review`.

## Hard Rules

- **`lemo_render` is the only runtime.** The clip is rendered by the vendored
  Lemo engine; `render_runtime` is `lemo`. Remotion, HyperFrames and FFmpeg are
  not substitutes — `video_compose` rejects `lemo` work, and a runtime swap is a
  contract violation.
- **The master is silent.** `clip.json.sound` stays `"none"` and the visual
  master (`renders/visual-master.mp4`) must have no audio. Accents are added
  post-render by `lemo_sound_design` onto a copy; the tool never re-encodes video.
- **Inspect the real output.** A render is not done until you have read the
  contact sheet and four full-size frames and probed the file. Do not present a
  clip you have not looked at.
- **Deterministic render.** Re-running the same clip must produce the same
  frames; do not introduce a clock or randomness at compose time.
- **SFX is bundled and local.** Cue only from the visible beats and the bundled
  `.agents/skills/hyperframes-media/assets/sfx/manifest.json`. Never generate
  audio over the network, and never ask the user to pick individual effects.

## Process

### Step 1. Render the visual master

Render the silent master to a stable path, not the final:

```
.venv/bin/python -c "from tools.video.lemo_render import LemoRender; \
  print(LemoRender().execute({'operation':'render','project_id':'<id>','clip_id':'<clip_id>',\
  'output_path':'renders/visual-master.mp4'}).data)"
```

Run it inside the Nix shell (`nix develop -c bash -lc '<cmd>'`) — Node and
Chromium come from there. For a long clip, `render_start` returns a `job_id`; poll
`job_status` (and `job_cancel` to stop). `render` runs `ffprobe` and asserts an
H.264 stream, `yuv420p`/`yuvj420p`, the locked size/fps, duration within one
frame, and no audio when `sound == "none"`.

### Step 2. Build the review evidence

`stills` writes the frames and the labelled **contact** sheet under
`projects/<id>/review/<clip_id>/`. Then run `report` **with
`output_path: 'renders/visual-master.mp4'`** so `lemo_qa` describes the silent
master:

```
.venv/bin/python -c "from tools.video.lemo_render import LemoRender; \
  print(LemoRender().execute({'operation':'report','project_id':'<id>','clip_id':'<clip_id>',\
  'output_path':'renders/visual-master.mp4'}).data)"
```

`report` returns `lemo_qa` with `style_id`, `clip_id`, `duration_seconds`,
`resolution`, `fps`, `contact_sheet`, `frames` (at least four), `probe` and
`output_path` (the master). Passing `output_path` explicitly is required:
`report` defaults to `renders/final.mp4`, which does not exist yet.

### Step 3. Inspect

Read the **contact** sheet in full, then open **four** full-size frames — an
opening, a middle and a late frame plus the peak beat. Confirm each of the
following and record an issue for any that fails:

- `ffprobe`: container valid, duration matches the locked clip length, size and
  fps match, no audio (the master is silent), no black frames.
- The frame is not blank; text is readable; the style reads as intended.
- The composition is the user's subject, not the demo's.

### Step 4. Choose 0–3 cues

Read `.agents/skills/hyperframes-media/assets/sfx/manifest.json` and match its
effect **descriptions** to the visible beats in the frames you just inspected.
`window.EV` is **not a sound-cue contract** — it never authorized a cue and a
missing/extra `EV` entry is not evidence for or against an accent. Choose from
the picture:

- Prefer **one to three distinct accents**; zero is fine for a graphic that needs
  no sound.
- Never add a cue for an action that is not on screen.
- Default mode is `auto`; use `quiet` for a subtle brief and `off` when the user
  asked for silence. Do not ask the user to choose individual effects.
- The catalog key plus the manifest hash pins the exact source file; the tool
  result records the resolved path.

### Step 5. Write the cue plan

Write `projects/<id>/lemo/sound-design.json` with the schema's fields
(`schemas/lemo/sound_design.schema.json`). Compute the manifest hash first:

```
.venv/bin/python -c "from tools.video.lemo.sound_design import manifest_sha256; print(manifest_sha256())"
```

Example:

```json
{
  "version": "1.0",
  "clip_id": "<clip_id>",
  "mode": "auto",
  "duration_seconds": 6,
  "master_path": "renders/visual-master.mp4",
  "output_path": "renders/final.mp4",
  "library": {
    "manifest": ".agents/skills/hyperframes-media/assets/sfx/manifest.json",
    "sha256": "<64-hex>"
  },
  "cues": [
    { "catalog_key": "whoosh-short", "start_seconds": 0.4,
      "volume": 0.2, "rationale": "title snaps into place" }
  ],
  "selection": { "status": "selected", "reason": "one accent on the title" }
}
```

### Step 6. Run the sound design

```
.venv/bin/python -c "from tools.video.lemo_sound_design import LemoSoundDesign; \
  print(LemoSoundDesign().execute({'operation':'apply','project_id':'<id>','clip_id':'<clip_id>'}).data)"
```

Confirm `status` is `mixed`, `silent_no_match`, or `disabled`. The video is
copied from the master and audio is muxed in; the final is
`projects/<id>/renders/final.mp4`, and `final_path` points at it. `mix_path` is
the intermediate SFX WAV (`projects/<id>/assets/audio/<clip_id>-sfx.wav`), and
is `null` for a silent copy (`silent_no_match` / `disabled`) — never present the
WAV as the final.

### Step 7. Listen

**Listen** to the final with
`ffplay -nodisp -autoexit projects/<id>/renders/final.mp4` if a playback device
exists. The final's video stream is copied from the master, so the master frames
you inspected are the final frames; still probe the final to confirm dimensions,
FPS, duration, and audio. If no playback device exists, record that limitation in
`final_review.checks.audio_spotcheck.issues` — an ffprobe audio stream alone is
not a listening review.

### Step 8. Write `render_report` + `final_review` (canonical)

`render_report.outputs` is the **final** MP4, with `audio_codec: "aac"` when
mixed and no `audio_codec` for a silent copy. `verification_notes` names both
probes (master and final). `metadata.lemo_qa` is the master QA block from
`report`; `metadata.sound_design` is the tool result (status, cue plan path,
cues, manifest hash, mix path, final probe):

```json
{
  "version": "1.0",
  "outputs": [
    { "path": "projects/<id>/renders/final.mp4", "format": "mp4", "codec": "h264",
      "audio_codec": "aac",
      "resolution": "1920x1080", "fps": 24, "duration_seconds": 6,
      "file_size_bytes": 12345 }
  ],
  "verification_notes": [
    "master ffprobe: h264 yuv420p 1920x1080 24fps 6.0s, no audio",
    "final ffprobe: h264 + aac 1920x1080 24fps 6.0s"
  ],
  "metadata": {
    "lemo_qa": { "style_id": "<id>", "clip_id": "<clip_id>",
      "duration_seconds": 6, "resolution": "1920x1080", "fps": 24,
      "contact_sheet": "projects/<id>/review/<clip_id>-contact.png",
      "frames": ["<frame 1>", "<frame 2>", "<frame 3>", "<frame 4>"],
      "probe": { "streams": ["..."] },
      "output_path": "projects/<id>/renders/visual-master.mp4" },
    "sound_design": { "status": "mixed",
      "cue_plan_path": "projects/<id>/lemo/sound-design.json",
      "cues": [
        { "catalog_key": "whoosh-short",
          "path": ".agents/skills/hyperframes-media/assets/sfx/whoosh-short.mp3",
          "start_seconds": 0.4, "end_seconds": 0.97,
          "volume": 0.2, "rationale": "title snaps into place" }
      ],
      "manifest_sha256": "<64-hex>",
      "mix_path": "projects/<id>/assets/audio/<clip_id>-sfx.wav",
      "probe": { "streams": ["..."] } }
  }
}
```

`final_review.output_path` is the **final**; `checks.technical_probe.has_audio`
is `true` only when the final is mixed (false for `silent_no_match` / `disabled`);
`checks.audio_spotcheck` uses the existing fields honestly —
`narration_present: false`, `music_present: false`, `unexpected_silence` only for
an unexpected gap, `clipping_detected` from the listen, and `mix_intelligible`
only if you actually listened. Put intentional-silence reasons or listening
limitations in `audio_spotcheck.issues`. `checks.promise_preservation.render_runtime_used`
must be `"lemo"`, and `checks.visual_spotcheck.frames_sampled` must be at least 4
with the inspected `frame_paths`:

```json
{
  "version": "1.0",
  "output_path": "projects/<id>/renders/final.mp4",
  "status": "pass",
  "checks": {
    "technical_probe": { "valid_container": true, "duration_seconds": 6,
      "resolution": "1920x1080", "fps": 24, "has_audio": true, "codec": "h264" },
    "visual_spotcheck": { "frames_sampled": 4, "frame_paths": ["...", "..."],
      "black_frames_detected": false, "unreadable_text": false },
    "audio_spotcheck": { "narration_present": false, "music_present": false,
      "unexpected_silence": false, "clipping_detected": false,
      "mix_intelligible": true, "issues": [] },
    "promise_preservation": { "delivery_promise_honored": true,
      "render_runtime_used": "lemo", "runtime_swap_detected": false },
    "subtitle_check": { "subtitles_expected": false, "subtitles_present": false }
  },
  "recommended_action": "present_to_user"
}
```

### Step 9. Submit

Validate both artifacts against their schemas and write the checkpoint. `compose`
is **not** gated (`human_approval_default: false`) — proceed to present, unless a
review finding sets `final_review.status` to `revise` or `fail`, in which case
fix and re-render.
