from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]


def read(rel):
    return (REPO_ROOT / rel).read_text(encoding="utf-8")


def test_lemo_compose_stage_requires_sound_design():
    manifest = yaml.safe_load(read("pipeline_defs/lemo.yaml"))
    compose = next(s for s in manifest["stages"] if s["name"] == "compose")
    assert "lemo_sound_design" in compose["required_tools"]
    assert "lemo_sound_design" in compose["tools_available"]
    assert any("sound" in item.lower() for item in compose["review_focus"])
    assert any("sound" in item.lower() for item in compose["success_criteria"])


def test_compose_director_documents_master_and_sfx():
    text = read("skills/pipelines/lemo/compose-director.md")
    for token in (
        "visual-master.mp4", "lemo_sound_design",
        "lemo/sound-design.json", "renders/final.mp4", "listen",
    ):
        assert token in text


def test_compose_director_separates_final_path_from_mix_path():
    text = read("skills/pipelines/lemo/compose-director.md")
    assert "final_path" in text
    assert "mix_path" in text
    # mix_path must be described as the intermediate SFX WAV, never as the
    # deliverable; the final is renders/final.mp4 and final_path points at it.
    assert "mix_path` / `final_path` in the result point" not in text
    assert "intermediate" in text
    assert "null" in text


def test_compose_director_sound_design_cues_are_objects():
    text = read("skills/pipelines/lemo/compose-director.md")
    # metadata.sound_design.cues is the tool's _cue_summary shape: cue objects,
    # not bare catalog-key strings.
    assert '"cues": ["whoosh-short"]' not in text
    assert "catalog_key" in text


def test_idea_director_no_longer_promises_style_foley():
    text = read("skills/pipelines/lemo/idea-director.md")
    assert "post-render" in text
    assert "or `foley` when the style ships effects" not in text


def test_clip_director_does_not_treat_ev_as_sound_cues():
    text = read("skills/pipelines/lemo/clip-director.md")
    assert "not a sound-cue contract" in text


def test_agent_guide_documents_standalone_sfx():
    text = read("AGENT_GUIDE.md")
    assert "lemo_sound_design" in text
    assert "post-render" in text


def test_bundled_sfx_docs_use_the_actual_inventory():
    for rel in (
        ".agents/skills/hyperframes-media/references/sfx.md",
        ".agents/skills/hyperframes-media/SKILL.md",
        ".agents/skills/hyperframes-media/scripts/audio.mjs",
        ".agents/skills/hyperframes-media/scripts/lib/sfx.mjs",
    ):
        assert "21-file" not in read(rel)
