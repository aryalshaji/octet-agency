"""Read client project status from projects/*/STATUS.md.

    python bridges/projects.py        # print one line per project

Each STATUS.md holds a table: Stage | Owner | State | Updated | Notes.
"""
from __future__ import annotations

from pathlib import Path

from common import ROOT

PROJECTS_DIR = ROOT / "projects"
STATES = ["Not started", "In progress", "Done", "Needs approval", "Blocked"]


def _norm_state(value: str) -> str:
    key = value.strip().lower()
    for state in STATES:
        if state.lower() == key:
            return state
    return "Unknown"


def parse_status(path: Path) -> dict | None:
    """Return {'slug', 'title', 'stages': [...]} or None if the file has no stage table."""
    text = path.read_text(encoding="utf-8")
    title = path.parent.name
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].replace(": project status", "").strip()
            break
    stages = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 5:
            continue
        if cells[0].lower() == "stage" or set(cells[0]) <= set("-: "):
            continue
        stages.append(
            {"stage": cells[0], "owner": cells[1], "state": _norm_state(cells[2]), "updated": cells[3], "notes": cells[4]}
        )
    if not stages:
        return None
    return {"slug": path.parent.name, "title": title, "stages": stages}


def scan_projects() -> list[dict]:
    if not PROJECTS_DIR.exists():
        return []
    found = []
    for folder in sorted(PROJECTS_DIR.iterdir()):
        status = folder / "STATUS.md"
        if folder.name.startswith(("_", ".")) or not status.is_file():
            continue
        project = parse_status(status)
        if project:
            found.append(project)
    return found


def current_stage(project: dict) -> dict | None:
    """The first stage that is not Done, or None when every stage is Done."""
    for stage in project["stages"]:
        if stage["state"] != "Done":
            return stage
    return None


def summarize(project: dict) -> str:
    stage = current_stage(project)
    if stage is None:
        return f"{project['title']}: all {len(project['stages'])} stages Done"
    return f"{project['title']}: {stage['stage']} ({stage['owner']}), {stage['state']}"


if __name__ == "__main__":
    projects = scan_projects()
    if not projects:
        print("No projects found in projects/.")
    for item in projects:
        print(summarize(item))
