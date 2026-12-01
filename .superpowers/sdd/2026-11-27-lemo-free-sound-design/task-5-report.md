# Task 5 — Acceptance verification report

**Feature:** Lemo free sound-design (standalone clips, local bundled SFX)
**Branch:** `master`
**Date:** 2026-12-01
**Workspace:** `/home/superkat01/github/StudioKat`
**Python:** `.venv/bin/python` (Python 3.11.17)

## Outcome

DONE. The acceptance fix (plan-doc example) was applied and committed; Steps 1,
2, 4, 5, 6 pass and Step 3 (full suite under Nix) is green. No test was changed
or weakened. No `projects/`, generated media, `CHECKPOINT.md`, or
`.superpowers/` files were committed.

---

## Acceptance fix — plan doc vs. contract scan (RED → GREEN)

The full suite failed at
`tests/contracts/test_skill_execute_examples.py::test_examples_are_discovered`
because `docs/superpowers/plans/2026-11-27-lemo-free-sound-design.md:563`
contained the literal `AudioMixer().execute({...})`. The contract scanner's
`_CALL_RE` treats any `Class().execute({` as an example and then could not parse
the `{...}` placeholder as a dict, so `_top_level_keys()` returned `[]`.

Per the controller ruling and the established precedent in
`docs/superpowers/specs/2026-11-23-preexisting-failures-triage.md` (row 2), the
plan doc was fixed, not the test. One-line reword:

```diff
-- `_mix(...)` — ... then calls `AudioMixer().execute({...})` with `operation="full_mix"`, ...
+- `_mix(...)` — ... then calls `AudioMixer().execute(...)` with `operation="full_mix"`, ...
```

`AudioMixer().execute(...)` no longer matches `\.execute\(\{`, so the prose keeps
its meaning while the scanner skips it.

### RED (before fix)

```
$ .venv/bin/python -m pytest tests/contracts/test_skill_execute_examples.py::test_examples_are_discovered -v
...
tests/contracts/test_skill_execute_examples.py::test_examples_are_discovered FAILED [100%]
...
>       assert all(keys for _, _, keys in EXAMPLES), "an example's keys could not be parsed"
E       AssertionError: an example's keys could not be parsed
E       assert False
============================== 1 failed in 1.08s ==============================
```

### GREEN (after fix)

```
$ .venv/bin/python -m pytest tests/contracts/test_skill_execute_examples.py::test_examples_are_discovered -v
tests/contracts/test_skill_execute_examples.py::test_examples_are_discovered PASSED [100%]
============================== 1 passed in 1.07s ==============================
```

### Full contracts file (no new discovery failure)

```
$ .venv/bin/python -m pytest tests/contracts -q
1731 passed, 11 skipped in 38.74s
```

### Commit

The plan doc is tracked but matches `.gitignore` (`docs/superpowers/`); it was
force-added consistently with the earlier handoff commit.

```
$ git add -f docs/superpowers/plans/2026-11-27-lemo-free-sound-design.md
$ git -c commit.gpgsign=false commit -m "docs(lemo): make the plan example parseable for the contract scan"
[master 6a02ad6] docs(lemo): make the plan example parseable for the contract scan
 1 file changed, 1 insertion(+), 1 deletion(-)
```

---

## Step 1 — new tests

```
$ .venv/bin/python -m pytest tests/lemo/test_sound_design_plan.py tests/lemo/test_lemo_sound_design_tool.py tests/contracts/test_lemo_sound_design_docs.py -v
...
============================== 42 passed in 8.67s ==============================
```

Breakdown: 21 in `test_sound_design_plan.py`, 15 in
`test_lemo_sound_design_tool.py`, 6 in `test_lemo_sound_design_docs.py`.

## Step 2 — existing Lemo suite

```
$ .venv/bin/python -m pytest tests/lemo -q
...........................................................              [100%]
131 passed in 17.97s
```

## Step 3 — full suite under Nix

```
$ nix develop -c bash -lc 'cd /home/superkat01/github/StudioKat && .venv/bin/python -m pytest -q'
...
[100%]
3442 passed, 17 skipped, 1 subtests passed in 1057.72s (0:17:37)
EXIT=0
```

Baseline was 3,395 passed / 17 skipped / 1 subtest; the new tests lift it to
3,442 passed (+47). The previously failing
`test_examples_are_discovered` is green.

## Step 4 — pilot acceptance under Nix

```
$ nix develop -c bash -lc 'cd /home/superkat01/github/StudioKat && PYTHONPATH=$PWD .venv/bin/python -m pytest tests/lemo/test_pilot_accept.py -v'
...
tests/lemo/test_pilot_accept.py::test_aspects_tuple_order PASSED         [100%]
============================== 9 passed in 0.15s ==============================
```

The visual renderer is unchanged, so this passes as a regression check.

---

## Step 5 — exercise a real clip and listen

**Clip:** `projects/lemo-e2e/lemo/clips/clip-01` (swiss-motion, 1920x1080,
24 fps, `duration_seconds: 6`, `sound: "none"`).

### 5.1 Silent master

The existing render probed clean (h264, 1920x1080, 24/1, 6.000 s, one video
stream, no audio), so it was copied to the master path:

```
$ cp projects/lemo-e2e/renders/final.mp4 projects/lemo-e2e/renders/visual-master.mp4
fc0a6ce25f76c25ba6506c2d75bec4aa686dc3711789ff0e433fe014b1b1d538  visual-master.mp4
fc0a6ce25f76c25ba6506c2d75bec4aa686dc3711789ff0e433fe014b1b1d538  final.mp4
```

### 5.2 Plan (`mode: "auto"`, one bundled cue)

`projects/lemo-e2e/lemo/sound-design.json`:

```json
{
  "version": "1.0",
  "clip_id": "clip-01",
  "mode": "auto",
  "duration_seconds": 6,
  "master_path": "renders/visual-master.mp4",
  "output_path": "renders/final.mp4",
  "library": {
    "manifest": ".agents/skills/hyperframes-media/assets/sfx/manifest.json",
    "sha256": "1b1aae06c6e25412e1d217ebf1e646a0ed36410c0fcad11acdb8f5d5e5b7dc10"
  },
  "cues": [
    {
      "catalog_key": "whoosh-short",
      "start_seconds": 0.4,
      "volume": 0.2,
      "rationale": "one accent as the modular grid settles at the opening"
    }
  ],
  "selection": {"status": "selected", "reason": "one accent on the opening motion"}
}
```

The `library.sha256` was produced with
`from tools.video.lemo.sound_design import manifest_sha256`.

### 5.3 Apply — real result data

```
$ .venv/bin/python -c "from tools.video.lemo_sound_design import LemoSoundDesign; print(LemoSoundDesign().execute({'operation':'apply','project_id':'lemo-e2e','clip_id':'clip-01'}).data)"
SUCCESS True
STATUS mixed
CUES: [{"catalog_key":"whoosh-short","start_seconds":0.4,"end_seconds":0.97,"volume":0.2,...}]
MIX:   projects/lemo-e2e/assets/audio/clip-01-sfx.wav
MASTER: projects/lemo-e2e/renders/visual-master.mp4
FINAL:  projects/lemo-e2e/renders/final.mp4
AUDIO_EXPECTED True
```

### 5.4 Probe — final vs. master

| file | duration | streams |
|---|---|---|
| `visual-master.mp4` | 6.000000 | video h264 1920x1080 24/1 (no audio) |
| `final.mp4` | 6.000000 | video h264 1920x1080 24/1 + audio aac 44100 Hz stereo |

- Final duration equals the master (6.000 s), never longer.
- AAC audio stream present (`aac`, 44100 Hz, 2 channels).
- Video stream copied unchanged: packet MD5 of `0:v:0` is identical for both
  files (`MD5=734a8c79a7707bd8eac396ee6b80fcf5`).

### 5.5 Listen

Audio hardware is present: `/dev/snd` with `pcmC0D0p`, `pcmC1D3p`, etc.;
`/proc/asound/cards` lists `USB-Audio - USB Advanced Audio Device` and
`HDA-Intel - HDA Intel PCH`.

```
$ ffplay -nodisp -autoexit projects/lemo-e2e/renders/final.mp4
ffplay version 8.1.3 ...
Input #0 ... Duration: 00:00:06.00
Stream #0:1 Audio: aac (LC), 44100 Hz, stereo, fltp, 21 kb/s
... playback reaches ~5.92 s, exit 0
```

Timed playback: `ffplay rc=0 elapsed=6.29s` — real-time playback (a dummy/null
sink would drain immediately), so an audio device was opened and consumed the
samples in real time.

**Listening limitation (recorded verbatim, not overstated):** this is a
non-human agent session, so a subjective ear review of timbre/timing cannot be
asserted. What is verified is device-level playback (exit 0, real-time) plus
decoded-signal analysis below. The composed cue is present and audible in its
window:

```
# full stream
mean_volume: -43.3 dB   max_volume: -16.1 dB
# cue window 0.4-0.97 s
RMS level dB: -33.14   Peak level dB: -16.34
# quiet window 2.0-2.5 s (outside the cue)
RMS level dB: -inf     Peak level dB: -inf   (digital silence)
```

So: the whoosh-short accent is mixed at ~0.2, peaks around -16 dB in its
0.4–0.97 s window, and the rest of the clip is silent as intended. No human ear
review was performed.

### 5.6 `silent_no_match` byte-identity

Plan: `mode: "auto"`, `cues: []`,
`selection: {"status": "silent_no_match", "reason": "no bundled cue genuinely
fits the reviewed motion"}`.

```
SUCCESS True   STATUS silent_no_match   AUDIO_EXPECTED False
fc0a6ce25f76c25ba6506c2d75bec4aa686dc3711789ff0e433fe014b1b1d538  visual-master.mp4
fc0a6ce25f76c25ba6506c2d75bec4aa686dc3711789ff0e433fe014b1b1d538  final.mp4
cmp visual-master.mp4 final.mp4 -> IDENTICAL
ffprobe streams: stream|codec_name=h264|codec_type=video|   (no audio)
```

### 5.7 `quiet` mode (optional)

Plan: `mode: "quiet"`, `whoosh-short` at `volume: 0.1` (≤ the 0.12 cap),
`selection.status: "selected"`.

```
SUCCESS True   STATUS mixed
# cue window 0.4-0.97 s
RMS level dB: -39.17   Peak level dB: -22.32
```

About 6 dB below the `auto` run, consistent with 0.1 vs 0.2. The `auto` mixed
deliverable was then restored to `renders/final.mp4`
(`sha256 cdbe55db…5401a1`).

---

## Step 6 — tree check

```
$ git status --short --untracked-files=all
(no output — clean working tree)
$ git log --oneline -2
6a02ad6 docs(lemo): make the plan example parseable for the contract scan
21d83c2 chore: record task 4 completion and acceptance ruling
```

Only the intended acceptance-fix commit exists. No `projects/`, no generated
media, no `CHECKPOINT.md`, and no `.superpowers/` content is tracked. The
real-clip evidence under `projects/lemo-e2e` and the report under
`.superpowers/` are gitignored.

---

## Concerns

- **Listening is device-level, not ear-level.** ffplay opened a real ALSA device
  and played 6.29 s in real time; decoded-signal analysis confirms the accent
  sits in its intended window with silence elsewhere. A human ear review was not
  possible in this agent session and is not claimed.
- **Plan doc is tracked despite `.gitignore`.** It lives under
  `docs/superpowers/`, which is ignored; the acceptance fix was committed with
  `git add -f` to match the existing handoff state. This is expected given the
  controller ruling.
- **`projects/` mutated only for evidence.** `projects/lemo-e2e` was used for
  the real-clip exercise and is gitignored/regenerable; nothing under
  `projects/` was committed.