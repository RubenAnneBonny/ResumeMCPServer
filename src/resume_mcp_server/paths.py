from __future__ import annotations

import os
from pathlib import Path


def _repo_root() -> Path:
    env = os.environ.get("RESUME_MCP_ROOT")
    if env:
        return Path(env).resolve()
    # src/resume_mcp_server/paths.py -> repo root is three parents up
    return Path(__file__).resolve().parents[2]


REPO_ROOT: Path = _repo_root()
DATA_DIR: Path = REPO_ROOT / "data"
TEMPLATES_DIR: Path = REPO_ROOT / "templates"
OUTPUT_DIR: Path = REPO_ROOT / "output"

PERSONAL_INFO_PATH: Path = DATA_DIR / "personal_info.json"
PERSONAL_INFO_EXAMPLE_PATH: Path = DATA_DIR / "personal_info.example.json"
UI_GUIDELINES_PATH: Path = DATA_DIR / "ui_guidelines.json"
UI_GUIDELINES_EXAMPLE_PATH: Path = DATA_DIR / "ui_guidelines.example.json"
RESUME_TEMPLATE_PATH: Path = TEMPLATES_DIR / "resume.tex.j2"


def ensure_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# One folder per job application: output/<name>/ holds that job's resume, any
# cover letter, the saved job posting, and anything else produced for it. The
# FOLDER carries the job identity, so files inside it use fixed, generic names
# (Resume.pdf, CoverLetter.pdf, JobPosting.txt) instead of repeating the job
# name. Two older layouts still resolve on read: job-named files inside the
# folder, and everything flat in output/.
RESUME_BASENAME: str = "Resume"
COVER_LETTER_BASENAME: str = "CoverLetter"
JOB_POSTING_FILENAME: str = "JobPosting.txt"


def job_dir(name: str, create: bool = False) -> Path:
    """Folder holding every artifact for the job application `name`."""
    d = OUTPUT_DIR / name
    if create:
        d.mkdir(parents=True, exist_ok=True)
    return d


def job_file(name: str, suffix: str, create: bool = False) -> Path:
    """Path to output/<name>/Resume<suffix>.

    With create=True the folder is made and the current path is returned, so
    writes always use the current layout. Without it, an older job-named or
    flat path is returned when that is the only one present.
    """
    d = job_dir(name, create=create)
    current = d / f"{RESUME_BASENAME}{suffix}"
    if create or current.exists():
        return current
    for legacy in (d / f"{name}{suffix}", OUTPUT_DIR / f"{name}{suffix}"):
        if legacy.exists():
            return legacy
    return current


def cover_letter_file(name: str, suffix: str, create: bool = False) -> Path:
    """Path to output/<name>/CoverLetter<suffix>."""
    d = job_dir(name, create=create)
    current = d / f"{COVER_LETTER_BASENAME}{suffix}"
    if create or current.exists():
        return current
    legacy = d / f"{name}_cover_letter{suffix}"
    return legacy if legacy.exists() else current


def job_posting_path(name: str, create: bool = False) -> Path:
    """Path to the saved job posting for `name`."""
    d = job_dir(name, create=create)
    current = d / JOB_POSTING_FILENAME
    if create or current.exists():
        return current
    legacy = d / "job_posting.txt"
    return legacy if legacy.exists() else current
