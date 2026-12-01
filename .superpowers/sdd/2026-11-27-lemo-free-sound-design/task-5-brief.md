### Task 5: Acceptance verification

**Files:** none expected; commit only if a fix is needed.

- [ ] **Step 1: Run the new tests**

Run: `.venv/bin/python -m pytest tests/lemo/test_sound_design_plan.py tests/lemo/test_lemo_sound_design_tool.py tests/contracts/test_lemo_sound_design_docs.py -v`
Expected: PASS.

- [ ] **Step 2: Run the existing Lemo suite**

Run: `.venv/bin/python -m pytest tests/lemo -v`
Expected: PASS, including the existing 95 Lemo tests and the new ones.

- [ ] **Step 3: Run the full suite under Nix**

Run:
```sh
nix develop -c bash -lc 'cd /home/superkat01/github/StudioKat && .venv/bin/python -m pytest'
```
Expected: PASS (the prior baseline was 3,395 passed, 17 skipped, 1 subtest passed; the new tests add to the pass count).

- [ ] **Step 4: Run the pilot acceptance**

Run:
```sh
nix develop -c bash -lc 'cd /home/superkat01/github/StudioKat && PYTHONPATH=$PWD .venv/bin/python -m pytest tests/lemo/test_pilot_accept.py -v'
```
Expected: PASS for the 15 curated styles. The visual renderer is unchanged, so this is a regression check.

- [ ] **Step 5: Exercise a real clip and listen**

Render or reuse a pilot clip, write a cue plan with one bundled cue, run `lemo_sound_design`, and probe the final. Repeat with one `quiet`-mode plan:

```sh
ffprobe -v error -print_format json -show_format -show_streams projects/<id>/renders/final.mp4
```

If a playback device exists:
```sh
ffplay -nodisp -autoexit projects/<id>/renders/final.mp4
```

If it does not, record the limitation. Do not claim a listening review from ffprobe alone. Confirm the final has the master's video dimensions/FPS, an AAC audio stream when mixed, and a duration no longer than the master. Also run one `silent_no_match` case and confirm the final is a byte-identical copy of the master with no audio.

- [ ] **Step 6: Check the tree**

Run: `git status --short --untracked-files=all`
Expected: only intended product changes; no `projects/`, no `docs/superpowers/`, no generated media. Commit any acceptance fix with a focused message; otherwise no commit.

---

## Self-Review Notes

- **Spec coverage:** standalone scope (global constraints + docs), silent renderer unchanged (Task 2 verifies `sound == "none"`; Task 5 regression), StudioKat cue choice (compose director), local-only assets (Task 1 fixed manifest/hash + Task 3 source guard), mixing/muxing (Task 3), silent fallback (Task 2), quiet/off/caps/overlap/end cap (Task 1/3), reproducibility (hash + deterministic sort), listening review (compose doc + Task 5), path safety (Task 1/2), report meaning (Task 4), 19-vs-21 inventory (Task 4).
- **Type consistency:** `resolve_cues` returns `Path` paths; the tool converts to strings in `AudioMixer` inputs and result data. `selection_status` returns the same three strings the plan schema uses.
- **Review Focus mapping:** each of the five failure modes has a named test in Tasks 1–3, plus the video-stream-unchanged and no-network checks in Task 3.
