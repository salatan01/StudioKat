# Final Whole-Branch Review — Fix Report

Feature: Lemo free sound-design (local post-render SFX layer)
Scope: the four Important findings from the final whole-branch review plus the
reviewer's recommended contract hardening. No product code changed; no
re-architecture. Staged files: the four below only.

Status: **DONE**

## Finding 1 — `compose-director.md` misdescribed `mix_path`

**Problem.** The prose said "`mix_path` / `final_path` in the result points at
it" (the final). In the tool, `mix_path` is the intermediate
`projects/<id>/assets/audio/<clip_id>-sfx.wav` and is `None` for
`silent_no_match` / `disabled`; only `final_path` is the deliverable.

**Change.** `skills/pipelines/lemo/compose-director.md` now says the final is
`projects/<id>/renders/final.mp4` and `final_path` points at it, while `mix_path`
is the intermediate SFX WAV and is `null` for a silent copy — with an explicit
"never present the WAV as the final."

**Covering test.** `tests/contracts/test_lemo_sound_design_docs.py::
test_compose_director_separates_final_path_from_mix_path` asserts both tokens
exist, the old misleading phrase is gone, and the words `intermediate` / `null`
appear.

RED (before doc fix):

```
FAILED tests/contracts/...::test_compose_director_separates_final_path_from_mix_path
>       assert "intermediate" in text
E       assert 'intermediate' in '# Compose Director — Lemo Pipeline ...'
```

GREEN: PASSED in the combined run below.

## Finding 2 — `sound_design.cues` shown as strings

**Problem.** The `render_report.metadata.sound_design` example had
`"cues": ["whoosh-short"]`, but `LemoSoundDesign._cue_summary` returns objects
(`catalog_key`, `path`, `start_seconds`, `end_seconds`, `volume`, `rationale`).

**Change.** The example now shows a full cue object matching `_cue_summary`,
consistent with the plan example's `whoosh-short` cue (start 0.4, end 0.97,
volume 0.2).

**Covering test.** `...::test_compose_director_sound_design_cues_are_objects`
asserts the bare-string shape `"cues": ["whoosh-short"]` is absent and
`catalog_key` is present.

RED (before doc fix):

```
FAILED tests/contracts/...::test_compose_director_sound_design_cues_are_objects
>       assert '"cues": ["whoosh-short"]' not in text
E       assert '"cues": ["whoosh-short"]' is contained here: ...
```

GREEN: PASSED in the combined run below.

## Finding 3 — audible/level behavior not asserted in CI

**Changes in `tests/lemo/test_lemo_sound_design_tool.py`:**

- `test_mix_request_disables_normalization_and_ducking`: added
  `captured["tracks"][0]["path"] == str(project / "renders/visual-master.mp4")`
  and `captured["tracks"][0]["volume"] == 0.2`, so the cue path and level sent
  to `AudioMixer` are pinned.
- `test_selected_cue_mixes_and_muxes_audio`: added a `volumedetect(path, *,
  start, duration)` helper that parses `mean_volume` / `max_volume` from ffmpeg
  stderr, then decodes the **final** and asserts:
  - pre-cue window (0.0–0.5 s) `max_volume < -60.0` (effectively silent),
  - cue window (0.5–1.0 s) `mean_volume > -45.0` and `max_volume > -25.0`.

Measured on the fixture (`whoosh-short` at 0.5 s, volume 0.2, ~2 s master):
pre-cue `-91.0 / -91.0 dB`, cue `-32.9 / -16.0 dB`. Margins are wide, so it will
not flake; a silent mix or a dropped level fails.

**RED-for-the-right-reason.** The measure path was run against a real silent AAC
stream (`anullsrc`) in the same cue window:

```
silent AAC cue-window levels: {'mean_volume': -91.0, 'max_volume': -91.0}
assert mean > -45 -> False
assert max  > -25 -> False
```

(Against the silent master the file has no audio stream at all, which also
fails.) **GREEN:** the real mixed final passes the assertions in the combined
run below.

## Finding 4 — transient checkpoint banner in `AGENT_GUIDE.md`

**Change.** Removed the `> **Active checkpoint (2026-11-27):** ...` block and its
`CHECKPOINT.md` reference from the top of `AGENT_GUIDE.md`. The mandatory
first-read guide is no longer stale.

Existing contract `...::test_agent_guide_documents_standalone_sfx` still passes
and the guide still documents `lemo_sound_design` / `post-render`.

## Cheap hardening applied

`tests/contracts/test_lemo_sound_design_docs.py` gained the two assertions above
(Finding 1 and Finding 2), keeping all existing assertions intact. The cue-object
check keys off the exact stale string, so a regression to string cues goes RED.

## Files changed

- `skills/pipelines/lemo/compose-director.md`
- `AGENT_GUIDE.md`
- `tests/lemo/test_lemo_sound_design_tool.py`
- `tests/contracts/test_lemo_sound_design_docs.py`

No product files changed. `.superpowers/` bookkeeping, `CHECKPOINT.md`, and
`projects/` were left untouched; only the four files above are staged.

## Verification (real output)

Command 1 — targeted:

```
$ .venv/bin/python -m pytest tests/lemo/test_lemo_sound_design_tool.py tests/contracts/test_lemo_sound_design_docs.py -v
...
tests/lemo/test_lemo_sound_design_tool.py::test_selected_cue_mixes_and_muxes_audio PASSED [ 43%]
tests/lemo/test_lemo_sound_design_tool.py::test_mix_request_disables_normalization_and_ducking PASSED [ 60%]
tests/contracts/test_lemo_sound_design_docs.py::test_compose_director_separates_final_path_from_mix_path PASSED [ 78%]
tests/contracts/test_lemo_sound_design_docs.py::test_compose_director_sound_design_cues_are_objects PASSED [ 82%]
...
============================== 23 passed in 8.65s ==============================
```

Command 2 — lemo suite:

```
$ .venv/bin/python -m pytest tests/lemo -q
131 passed in 17.98s
```

Command 3 — contracts suite:

```
$ .venv/bin/python -m pytest tests/contracts -q
1733 passed, 11 skipped in 48.74s
```

## Concerns

- None blocking. The decoded-signal test depends on ffmpeg's `volumedetect`
  output format (`mean_volume:` / `max_volume:`), which is stable across the
  project's ffmpeg; the helper asserts if the format changes rather than
  silently skipping.