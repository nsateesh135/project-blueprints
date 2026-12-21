"""Run with: python3 -m pytest tests   (or uv run --with pytest pytest tests)"""

import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bp  # noqa: E402

TEMPLATE_IDS = [t.id for t in bp.all_templates()]


def run(*args, cwd=ROOT):
    return subprocess.run([sys.executable, str(ROOT / "bp.py"), *args], capture_output=True, text=True, cwd=cwd)


def test_all_template_files_parse_and_rules_are_complete():
    for tid in ["_base", *TEMPLATE_IDS]:
        t = bp.load_template(tid)
        ids = [r.id for r in t.rules]
        assert len(ids) == len(set(ids)), f"duplicate rule ids in {tid}"
        for r in t.rules:
            assert r.stage in bp.STAGES, f"{tid}:{r.id} bad stage"
            assert r.severity in ("must", "should"), f"{tid}:{r.id} bad severity"
            assert r.why and (r.fix or r.manual), f"{tid}:{r.id} needs why + fix"
            assert r.manual or r.any or r.all or r.none or r.contains, f"{tid}:{r.id} has no check"


def test_glob_match():
    files = ["a.py", "src/pkg/x.py", "dags/d.py", ".github/workflows/ci.yml", "x/__pycache__/m.pyc"]
    assert bp.glob_match(files, "**/*.py") == ["a.py", "src/pkg/x.py", "dags/d.py"]
    assert bp.glob_match(files, ".github/workflows/*.{yml,yaml}") == [".github/workflows/ci.yml"]
    assert bp.glob_match(files, "**/__pycache__/*") == ["x/__pycache__/m.pyc"]


@pytest.mark.parametrize("tid", TEMPLATE_IDS)
def test_scaffold_passes_its_own_prod_audit(tid, tmp_path):
    t = bp.load_template(tid)
    clouds = t.cloud_overlays or ["none"]
    for cloud in clouds:
        dest = tmp_path / f"demo-{cloud}"
        r = run("new", tid, str(dest), "--name", "Demo Project", "--cloud", cloud)
        assert r.returncode == 0, r.stderr
        marker = tomllib.loads((dest / ".blueprint.toml").read_text())
        assert marker["template"] == tid
        # no unrendered tokens left anywhere
        for f in dest.rglob("*"):
            if f.is_file():
                text = f.read_text(errors="ignore")
                for tok in bp.TOKENS:
                    assert "{{" + tok + "}}" not in text, f"{f} has unrendered {tok}"
            assert "{{" not in f.name, f"unrendered path {f}"
        out = json.loads(run("audit", str(dest), "--stage", "prod", "--json").stdout)
        failing_must = [x["id"] for x in out["results"] if x["status"] == "fail" and x["severity"] == "must"]
        assert not failing_must, f"{tid}/{cloud} fresh scaffold fails: {failing_must}"


@pytest.mark.parametrize("tid", TEMPLATE_IDS)
def test_detect_recognises_own_scaffold(tid, tmp_path):
    t = bp.load_template(tid)
    cloud = t.cloud_overlays[0] if t.cloud_overlays else "none"
    dest = tmp_path / "demo"
    run("new", tid, str(dest), "--name", "Demo Project", "--cloud", cloud)
    (dest / ".blueprint.toml").unlink()
    best = bp.detect(dest)[0][1].id
    assert best == tid


def test_existing_never_overwrites(tmp_path):
    dest = tmp_path / "proj"
    dest.mkdir()
    (dest / "README.md").write_text("mine")
    r = run("new", TEMPLATE_IDS[0], str(dest), "--existing")
    assert r.returncode == 0
    assert (dest / "README.md").read_text() == "mine"


def test_non_empty_dir_refused_without_existing(tmp_path):
    (tmp_path / "x").write_text("x")
    assert run("new", TEMPLATE_IDS[0], str(tmp_path)).returncode != 0


def test_audit_flags_antipatterns_and_respects_waivers(tmp_path):
    (tmp_path / ".env").write_text("SECRET=1")
    (tmp_path / "app.db").write_text("")
    (tmp_path / ".blueprint.toml").write_text(
        'template = "data-engineering"\nstage = "dev"\n[waivers]\n"base.readme" = "testing"\n'
    )
    out = json.loads(run("audit", str(tmp_path), "--json").stdout)
    status = {x["id"]: x["status"] for x in out["results"]}
    assert status["base.no-secrets"] == "fail"
    assert status["base.no-artifacts"] == "fail"
    assert status["base.readme"] == "waived"
