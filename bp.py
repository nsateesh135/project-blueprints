#!/usr/bin/env python3
"""bp — project blueprints CLI (stdlib only, Python 3.11+).

  bp.py list                                  show available templates
  bp.py new <template> <dir> [--name ..]      scaffold a new project (base + template)
  bp.py new <template> <dir> --existing       add only the files a project is missing
  bp.py detect <dir>                          guess which template a project matches
  bp.py audit <dir> [--stage prod]            report gaps against the template's rules
  bp.py checklist <template> [--stage prod]   print the rules as a markdown checklist

Rules live in templates/<id>/template.toml. Stages are cumulative:
auditing at `prod` also checks every `dev` and `staging` rule.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
BASE_ID = "_base"
MARKER = ".blueprint.toml"
STAGES = ["dev", "staging", "prod"]
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", ".terraform", "target", "dbt_packages", ".mypy_cache", ".ruff_cache", ".pytest_cache"}
TOKENS = ("project_name", "project_slug", "description", "cloud", "year", "template")


# --------------------------------------------------------------------------- model


@dataclass
class Rule:
    id: str
    stage: str
    title: str
    why: str = ""
    fix: str = ""
    severity: str = "must"  # must | should
    any: list[str] = field(default_factory=list)  # pass if any glob matches
    all: list[str] = field(default_factory=list)  # pass if every glob matches
    none: list[str] = field(default_factory=list)  # pass if no glob matches (anti-patterns)
    contains: dict | None = None  # {glob=..., pattern=...}: some matching file contains regex
    when: list[str] = field(default_factory=list)  # rule only applies if one of these globs matches
    manual: bool = False  # cannot be checked from files; shown as a reminder


@dataclass
class Template:
    id: str
    name: str
    summary: str
    path: Path
    detect: dict
    rules: list[Rule]
    disable: list[str]
    cloud_overlays: list[str]


def load_template(tid: str) -> Template:
    path = TEMPLATES / tid
    f = path / "template.toml"
    if not f.exists():
        sys.exit(f"Unknown template '{tid}'. Run `bp.py list`.")
    data = tomllib.loads(f.read_text())
    meta = data.get("template", {})
    rules = [Rule(**r) for r in data.get("rule", [])]
    overlays = sorted(p.name for p in (path / "overlays").iterdir() if p.is_dir()) if (path / "overlays").is_dir() else []
    return Template(
        id=tid,
        name=meta.get("name", tid),
        summary=meta.get("summary", ""),
        path=path,
        detect=meta.get("detect", {}),
        rules=rules,
        disable=meta.get("disable", []),
        cloud_overlays=overlays,
    )


def all_templates() -> list[Template]:
    return [load_template(p.name) for p in sorted(TEMPLATES.iterdir()) if (p / "template.toml").exists() and p.name != BASE_ID]


def effective_rules(t: Template) -> list[Rule]:
    """Base rules + template rules. A template rule with the same id replaces the base one."""
    base = load_template(BASE_ID)
    by_id = {r.id: r for r in base.rules if r.id not in t.disable}
    for r in t.rules:
        by_id[r.id] = r
    return list(by_id.values())


# --------------------------------------------------------------------------- files


def project_files(root: Path) -> list[str]:
    """Files that are (or would be) committed. Uses git when available so ignored files don't count."""
    if (root / ".git").exists():
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard"],
            capture_output=True, text=True,
        )
        if out.returncode == 0:
            return [p for p in out.stdout.splitlines() if p and (root / p).exists()]
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            files.append(str(Path(dirpath, name).relative_to(root)))
    return files


def glob_match(files: list[str], pattern: str) -> list[str]:
    """fnmatch with `**/` also matching zero directories. Directory patterns ending in / match their contents."""
    m = re.search(r"\{([^{}]+)\}", pattern)
    if m:  # brace expansion: *.{yml,yaml}
        out: list[str] = []
        for alt in m.group(1).split(","):
            out += glob_match(files, pattern[: m.start()] + alt + pattern[m.end():])
        return sorted(set(out))
    pats = [pattern]
    if pattern.endswith("/"):
        pats = [pattern + "*"]
    expanded = []
    for p in pats:
        expanded.append(p)
        if p.startswith("**/"):
            expanded.append(p[3:])
        expanded.append(p.replace("/**/", "/"))
    return [f for f in files if any(fnmatch.fnmatch(f, p) for p in expanded)]


# --------------------------------------------------------------------------- commands


def cmd_list(_args) -> None:
    for t in all_templates():
        clouds = f"  [clouds: {', '.join(t.cloud_overlays)}]" if t.cloud_overlays else ""
        print(f"{t.id:<24} {t.name}{clouds}\n{'':<24} {t.summary}\n")


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def render(text: str, ctx: dict) -> str:
    for k in TOKENS:
        text = text.replace("{{" + k + "}}", ctx[k])
    return text


def copy_tree(src: Path, dest: Path, ctx: dict, existing: bool, written: list[str], skipped: list[str]) -> None:
    if not src.is_dir():
        return
    for path in sorted(src.rglob("*")):
        if path.is_dir() or path.name in (".DS_Store",) or "__pycache__" in path.parts:
            continue
        rel = render(str(path.relative_to(src)), ctx)
        target = dest / rel
        if target.exists():
            if rel not in written:  # files written by a higher layer in this run are overrides, not pre-existing
                skipped.append(rel)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.write_text(render(path.read_text(), ctx))
        except UnicodeDecodeError:
            shutil.copy2(path, target)
        if os.access(path, os.X_OK):
            target.chmod(0o755)
        written.append(rel)


def cmd_new(args) -> None:
    t = load_template(args.template)
    dest = Path(args.dir).expanduser().resolve()
    if dest.exists() and any(dest.iterdir()) and not args.existing:
        sys.exit(f"{dest} is not empty. Use --existing to add only missing files.")
    if t.cloud_overlays and args.cloud not in ("none", *t.cloud_overlays):
        sys.exit(f"Template '{t.id}' has overlays for: {', '.join(t.cloud_overlays)} (or 'none').")
    dest.mkdir(parents=True, exist_ok=True)
    name = args.name or dest.name
    ctx = {
        "project_name": name,
        "project_slug": slugify(name),
        "description": args.description or f"TODO: one-line description of {name}",
        "cloud": args.cloud,
        "year": str(dt.date.today().year),
        "template": t.id,
    }
    written: list[str] = []
    skipped: list[str] = []
    # order matters: template files win over base files with the same path, cloud overlay wins over both
    layers = [t.path / "overlays" / args.cloud, t.path / "skeleton", TEMPLATES / BASE_ID / "skeleton"]
    for layer in layers:
        copy_tree(layer, dest, ctx, args.existing, written, skipped)
    marker = dest / MARKER
    if not marker.exists():
        marker.write_text(
            f'# Which blueprint this project follows. Agents read this file.\n'
            f'template = "{t.id}"\n'
            f'stage = "dev"          # dev | staging | prod — raise it as the project matures\n'
            f'cloud = "{args.cloud}"\n\n'
            f'# Rules deliberately not followed, with a reason. e.g.\n'
            f'# [waivers]\n# "base.license" = "private internal repo"\n[waivers]\n'
        )
        written.append(MARKER)
    print(f"Scaffolded '{t.id}' into {dest}")
    print(f"  wrote {len(written)} files" + (f", kept {len(skipped)} existing" if skipped else ""))
    for w in written:
        print(f"    + {w}")
    print(f"\nNext: cd {dest} && git init && make setup   |   audit: bp.py audit {dest}")


def detect(root: Path, files: list[str] | None = None) -> list[tuple[int, Template]]:
    files = files if files is not None else project_files(root)
    scores = []
    for t in all_templates():
        score = 0
        for pat in t.detect.get("files", []):
            if glob_match(files, pat):
                score += 2
        for spec in t.detect.get("contains", []):
            for f in glob_match(files, spec["glob"])[:200]:
                try:
                    if re.search(spec["pattern"], (root / f).read_text(errors="ignore"), re.I | re.M):
                        score += spec.get("weight", 3)
                        break
                except OSError:
                    pass
        scores.append((score, t))
    return sorted(scores, key=lambda x: -x[0])


def cmd_detect(args) -> None:
    root = Path(args.dir).expanduser().resolve()
    marker = root / MARKER
    if marker.exists():
        print(f"{MARKER} says: {tomllib.loads(marker.read_text()).get('template')}")
    ranked = detect(root)
    for score, t in ranked[:4]:
        print(f"{score:>3}  {t.id}")
    if ranked[0][0] == 0:
        print("No signals matched — ask which template fits.")
    elif ranked[0][0] - ranked[1][0] <= 3:
        print(f"Ambiguous: {ranked[0][1].id} vs {ranked[1][1].id} — ask, then pin it in {MARKER}.")


def evaluate(rule: Rule, root: Path, files: list[str]) -> tuple[str, str]:
    """Returns (status, detail) where status is pass | fail | n/a | manual."""
    if rule.when and not any(glob_match(files, p) for p in rule.when):
        return "n/a", ""
    if rule.manual:
        return "manual", ""
    # `any` and `contains` together mean "either of these files exists, OR some file contains the pattern"
    any_ok = bool(rule.any) and any(glob_match(files, p) for p in rule.any)
    if rule.any and not rule.contains and not any_ok:
        return "fail", f"none of: {', '.join(rule.any)}"
    for p in rule.all:
        if not glob_match(files, p):
            return "fail", f"missing: {p}"
    if rule.none:
        hits = [f for p in rule.none for f in glob_match(files, p)]
        if hits:
            more = f" (+{len(hits) - 3} more)" if len(hits) > 3 else ""
            return "fail", "found: " + ", ".join(sorted(set(hits))[:3]) + more
    if rule.contains and not any_ok:
        rx = re.compile(rule.contains["pattern"], re.I | re.M)
        cands = glob_match(files, rule.contains["glob"])
        if not any(rx.search((root / f).read_text(errors="ignore")) for f in cands if (root / f).is_file()):
            alt = f"none of: {', '.join(rule.any)}; " if rule.any else ""
            return "fail", f"{alt}no {rule.contains['glob']} contains /{rule.contains['pattern']}/"
    return "pass", ""


def cmd_audit(args) -> int:
    root = Path(args.dir).expanduser().resolve()
    marker = tomllib.loads((root / MARKER).read_text()) if (root / MARKER).exists() else {}
    tid = args.template or marker.get("template")
    files = project_files(root)
    guessed, runner_up = False, None
    if not tid:
        ranked = detect(root, files)
        tid, guessed = ranked[0][1].id, True
        runner_up = ranked[1][1].id if ranked[0][0] - ranked[1][0] <= 3 else None
    stage = args.stage or marker.get("stage", "dev")
    waivers = marker.get("waivers", {})
    t = load_template(tid)
    upto = STAGES[: STAGES.index(stage) + 1]
    rules = [r for r in effective_rules(t) if r.stage in upto]

    results = []
    for r in rules:
        status, detail = ("waived", waivers[r.id]) if r.id in waivers else evaluate(r, root, files)
        results.append((r, status, detail))

    if args.json:
        print(json.dumps({
            "template": tid, "template_guessed": guessed, "ambiguous_with": runner_up, "stage": stage,
            "results": [{"id": r.id, "stage": r.stage, "severity": r.severity, "title": r.title,
                         "status": s, "detail": d, "why": r.why, "fix": r.fix} for r, s, d in results],
        }, indent=2))
    else:
        note = " (guessed — add a .blueprint.toml to pin it)" if guessed else ""
        if runner_up:
            note += f"\n  WARNING:  ambiguous — could also be '{runner_up}'; confirm with the user"
        print(f"Blueprint audit: {root.name}\n  template: {tid}{note}\n  stage:    {stage} (checks {' + '.join(upto)})\n")
        icon = {"pass": "✓", "fail": "✗", "n/a": "·", "manual": "?", "waived": "~"}
        for st in upto:
            group = [x for x in results if x[0].stage == st]
            if not group:
                continue
            print(f"── {st} " + "─" * 50)
            for r, s, d in sorted(group, key=lambda x: ["fail", "manual", "waived", "pass", "n/a"].index(x[1])):
                if s == "n/a" and not args.verbose:
                    continue
                sev = "MUST  " if r.severity == "must" else "should"
                print(f"  {icon[s]} {sev} {r.title}  [{r.id}]")
                if s == "fail":
                    if d:
                        print(f"           {d}")
                    if r.fix:
                        print(f"           fix: {r.fix}")
                elif s == "manual" and r.fix:
                    print(f"           check: {r.fix}")
                elif s == "waived":
                    print(f"           waived: {d}")
            print()
        fails = [x for x in results if x[1] == "fail"]
        must = [x for x in fails if x[0].severity == "must"]
        manual = [x for x in results if x[1] == "manual"]
        print(f"Summary: {len(must)} must-fix, {len(fails) - len(must)} should-fix, {len(manual)} manual checks, "
              f"{sum(1 for x in results if x[1] == 'pass')} passing.")
        nxt = STAGES.index(stage) + 1
        if not must and nxt < len(STAGES):
            print(f"Ready for '{STAGES[nxt]}'? Run: bp.py audit {args.dir} --stage {STAGES[nxt]}")
    return 1 if any(s == "fail" and r.severity == "must" for r, s, _ in results) and args.strict else 0


def cmd_checklist(args) -> None:
    t = load_template(args.template)
    upto = STAGES[: STAGES.index(args.stage) + 1]
    print(f"# {t.name} — checklist up to `{args.stage}`\n")
    for st in upto:
        print(f"## {st}\n")
        for r in [r for r in effective_rules(t) if r.stage == st]:
            print(f"- [ ] **{r.title}** ({r.severity}) — {r.why}")
        print()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="bp.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)

    n = sub.add_parser("new")
    n.add_argument("template")
    n.add_argument("dir")
    n.add_argument("--name")
    n.add_argument("--description")
    n.add_argument("--cloud", default="gcp", help="gcp | aws | none (only for templates with overlays)")
    n.add_argument("--existing", action="store_true", help="add missing files to an existing project")
    n.set_defaults(fn=cmd_new)

    d = sub.add_parser("detect")
    d.add_argument("dir")
    d.set_defaults(fn=cmd_detect)

    a = sub.add_parser("audit")
    a.add_argument("dir")
    a.add_argument("--template")
    a.add_argument("--stage", choices=STAGES)
    a.add_argument("--json", action="store_true")
    a.add_argument("--verbose", "-v", action="store_true", help="also show rules that don't apply")
    a.add_argument("--strict", action="store_true", help="exit 1 when a MUST rule fails (for CI)")
    a.set_defaults(fn=cmd_audit)

    c = sub.add_parser("checklist")
    c.add_argument("template")
    c.add_argument("--stage", choices=STAGES, default="prod")
    c.set_defaults(fn=cmd_checklist)

    args = p.parse_args(argv)
    return args.fn(args) or 0


if __name__ == "__main__":
    sys.exit(main())
