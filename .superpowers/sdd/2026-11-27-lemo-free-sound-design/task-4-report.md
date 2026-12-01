# Task 4 Report — Pipeline and documentation integration

**Status:** DONE
**Commit:** `5048edd` — `docs(lemo): document bundled post-render SFX in compose`
**Branch:** `master`

## What changed

Made the Lemo pipeline's commands, docs, and manifest describe the post-render
bundled-SFX step from Tasks 1–3, and corrected the stale HyperFrames SFX
inventory wording.

1. **`tests/contracts/test_lemo_sound_design_docs.py`** (new) — the six contract
   assertions from the brief's Step 1, written verbatim.
2. **`skills/pipelines/lemo/compose-director.md`** — rewrote the process to:
   render the silent visual master to `renders/visual-master.mp4` (Step 1); build
   evidence with `stills` + `report` **with `output_path: 'renders/visual-master.mp4'`**
   (Step 2); inspect the contact sheet and four full-size frames (Step 3); choose
   0–3 cues from the manifest descriptions, with `window.EV` explicitly **not a
   sound-cue contract** (Step 4); write `lemo/sound-design.json` and compute the
   manifest hash (Step 5); run `LemoSoundDesign().execute({...})` and confirm
   `mixed`/`silent_no_match`/`disabled` (Step 6); **listen** with `ffplay` and
   document the limitation when no device exists (Step 7); then write
   `render_report` (`outputs` = final, `audio_codec: aac` when mixed,
   `metadata.lemo_qa` = master QA, `metadata.sound_design` = tool result) and
   `final_review` (`output_path` = final, `has_audio` matches the result,
   `audio_spotcheck` fields used honestly) (Step 8); submit (Step 9).
3. **`skills/pipelines/lemo/idea-director.md`** — sound bullet now says `none` for
   every current style, silent master, bundled post-render SFX at compose is not
   style foley and does not change `clip.json.sound`; `style_lock` example changed
   from `"sound": "<none | foley>"` to `"sound": "none"`.
4. **`skills/pipelines/lemo/clip-director.md`** — `window.EV` described as
   style-specific events and **not a sound-cue contract**; sound design is chosen
   from rendered visual beats at compose.
5. **`pipeline_defs/lemo.yaml`** — added `lemo_sound_design` to the compose
   `required_tools` and `tools_available`; added the sound review-focus line and
   the sound success criterion; updated the idea stage's sound focus to `sound:
   "none"` + post-render SFX as a compose concern.
6. **`AGENT_GUIDE.md`** — replaced the "Foley is not currently available"
   paragraph with the standalone-SFX paragraph naming `lemo_sound_design`
   (bundled/local post-render SFX, modes auto/quiet/off, not style foley, no
   paid/network generation, host B-roll stays silent). The temporary "Active
   checkpoint" pointer (lines 7–9) was left untouched.
7. **Inventory fix** — replaced the stale `21-file` wording (and the two adjacent
   bare `21` counts) with `19` in the four listed files. The manifest was counted
   first: `.agents/skills/hyperframes-media/assets/sfx/manifest.json` has exactly
   **19 keys** (chime, click-soft, click, error, glitch-1/2/3, impact-bass-1/2,
   key-press, notification, ping, pop, riser, sparkle, typing, whoosh-cinematic,
   whoosh-short, whoosh).

## TDD RED / GREEN evidence

### RED (before doc edits)

Command: `.venv/bin/python -m pytest tests/contracts/test_lemo_sound_design_docs.py -v`

```
FAILED tests/contracts/test_lemo_sound_design_docs.py::test_lemo_compose_stage_requires_sound_design
FAILED tests/contracts/test_lemo_sound_design_docs.py::test_compose_director_documents_master_and_sfx
FAILED tests/contracts/test_lemo_sound_design_docs.py::test_idea_director_no_longer_promises_style_foley
FAILED tests/contracts/test_lemo_sound_design_docs.py::test_clip_director_does_not_treat_ev_as_sound_cues
FAILED tests/contracts/test_lemo_sound_design_docs.py::test_agent_guide_documents_standalone_sfx
FAILED tests/contracts/test_lemo_sound_design_docs.py::test_bundled_sfx_docs_use_the_actual_inventory
============================== 6 failed in 0.10s ===============================
```

Expected RED reasons: docs/pipeline still described the silent-only path and the
four HyperFrames files still said `21-file`.

### GREEN (final state)

Command: `.venv/bin/python -m pytest tests/contracts/test_lemo_sound_design_docs.py -v`

```
tests/contracts/test_lemo_sound_design_docs.py::test_lemo_compose_stage_requires_sound_design PASSED [ 16%]
tests/contracts/test_lemo_sound_design_docs.py::test_compose_director_documents_master_and_sfx PASSED [ 33%]
tests/contracts/test_lemo_sound_design_docs.py::test_idea_director_no_longer_promises_style_foley PASSED [ 50%]
tests/contracts/test_lemo_sound_design_docs.py::test_clip_director_does_not_treat_ev_as_sound_cues PASSED [ 66%]
tests/contracts/test_lemo_sound_design_docs.py::test_agent_guide_documents_standalone_sfx PASSED [ 83%]
tests/contracts/test_lemo_sound_design_docs.py::test_bundled_sfx_docs_use_the_actual_inventory PASSED [100%]
============================== 6 passed in 0.06s ===============================
```

### Regression suites

Command: `.venv/bin/python -m pytest tests/lemo -q`

```
........................................................................ [ 54%]
...........................................................              [100%]
131 passed in 18.86s
```

Command: `.venv/bin/python -m pytest tests/contracts -q`

```
1 failed, 1731 passed, 11 skipped in 38.43s
```

The single failure is **pre-existing and unrelated**:
`tests/contracts/test_skill_execute_examples.py::test_examples_are_discovered`.
It fails on `docs/superpowers/plans/2026-11-27-lemo-free-sound-design.md:563`
(a plan-doc `AudioMixer().execute({...})` example with `...` inside the dict).
Proof it is pre-existing: I stashed all my working changes (`git stash push -u`),
re-ran just that test — it still failed — then restored. The offending file is not
in my diff and is untouched by Task 4.

## Files changed (10, exactly as listed in the brief)

- `skills/pipelines/lemo/compose-director.md`
- `skills/pipelines/lemo/idea-director.md`
- `skills/pipelines/lemo/clip-director.md`
- `pipeline_defs/lemo.yaml`
- `AGENT_GUIDE.md`
- `.agents/skills/hyperframes-media/references/sfx.md`
- `.agents/skills/hyperframes-media/SKILL.md`
- `.agents/skills/hyperframes-media/scripts/audio.mjs`
- `.agents/skills/hyperframes-media/scripts/lib/sfx.mjs`
- `tests/contracts/test_lemo_sound_design_docs.py`

Nothing under `.superpowers/` or `CHECKPOINT.md` was staged or committed.

## Self-review findings

- **Contract-test wording vs. brief wording.** The brief's proposed review-focus
  line ("bundled local SFX only; cue plan present; ...") and success criterion
  ("final.mp4 has the intended audio ...") do not literally contain the string
  "sound", but the Step-1 test asserts `any("sound" in item.lower() ...)` for both
  `review_focus` and `success_criteria`. I added the word "sound" naturally to
  each line ("sound cue plan present", "intended sound/audio") so both the brief's
  intent and the binding test are satisfied.
- Kept all pre-existing needle tokens required by `tests/contracts/test_lemo_pipeline.py`
  (`lemo_render`, `contact`, `ffprobe`, `final_review`, `lemo_qa` in compose;
  `style`/`one question`/`clip`/`not a film`/`style_lock` in idea;
  `clip.json`/`clip.js`/`window.READY`/`original`/`stills` in clip).
- Aligned the `mix_path` example with the real tool output
  (`projects/<id>/assets/audio/<clip_id>-sfx.wav`, confirmed in
  `tools/video/lemo_sound_design.py`).
- Rewrapped the clip-director edit to the file's ~80-column style.
- New `execute()` examples in compose-director pass
  `test_skill_execute_examples_test_example_inputs_exist_in_tool_schema` (all
  parametrized cases passed), confirming `lemo_sound_design` is registered and
  accepts `operation`/`project_id`/`clip_id`.
- Left the "Active checkpoint" pointer in `AGENT_GUIDE.md` (lines 7–9) intact.

## Concerns

- One pre-existing, out-of-scope contract failure remains
  (`test_skill_execute_examples.py::test_examples_are_discovered`), caused by a
  plan doc not owned by this task. It should be fixed by whichever task owns
  `docs/superpowers/plans/2026-11-27-lemo-free-sound-design.md`, or the plan
  doc's `AudioMixer().execute({...})` prose could be reworded to avoid the
  parser. Not touched here to respect the "10 files only" staging boundary.
