"""Guard: the public repository must not carry company-specific information.

Two layers:

1. Generic rules that always run: only placeholder e-mail addresses, and no
   tracked files under the private, git-ignored folders.
2. A term list that is never committed. Put one term per line in
   `private_config/sensitive_terms.txt` (git-ignored), or point the
   `PROCURE_SENTINEL_TERMS` environment variable at a file elsewhere. Every
   tracked or new text file and every file path is checked against it. Without
   a term list this check is skipped, so the public repository holds neither
   the words nor their hashes.

Matching: Latin terms are compared on lower-cased [a-z0-9] tokens joined
without separators, so "Foo Bar", "foo-bar" and "FooBar" all hit "foo bar",
while "export" never hits "port". Other terms (e.g. Chinese) are plain
substrings.

Run `python3 tests/test_no_company_info.py` for a readable report.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TERMS_FILE = Path(os.environ.get("PROCURE_SENTINEL_TERMS", ROOT / "private_config" / "sensitive_terms.txt"))
PRIVATE_DIRS = ("private_config", "datarooms", "outputs", "checkpoints")
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "node_modules"}
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMAIL_ALLOWED = ("example.com", "example.org", "example.net", "noreply.github.com", "anthropic.com")
LATIN_TERM = re.compile(r"[a-z0-9 ._-]+")
TOKEN = re.compile(r"[a-z0-9]+")


def repo_files() -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=ROOT, capture_output=True, check=True,
        ).stdout.decode("utf-8")
        files = [ROOT / p for p in out.split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        files = [p for p in ROOT.rglob("*")
                 if p.is_file() and not (SKIP_DIRS | set(PRIVATE_DIRS)) & set(p.relative_to(ROOT).parts)]
    return [p for p in files if p.is_file()]


def read_text(path: Path) -> str | None:
    data = path.read_bytes()
    if b"\0" in data[:4096]:
        return None
    return data.decode("utf-8", errors="ignore")


def email_allowed(email: str) -> bool:
    """Only placeholder addresses may appear: example domains, noreply, git remotes."""
    local, _, domain = email.lower().rpartition("@")
    return ("example" in domain.split(".") or domain.endswith(EMAIL_ALLOWED)
            or (local == "git" and domain in ("github.com", "gitlab.com")))


def load_terms(path: Path = TERMS_FILE) -> list[str]:
    if not path.exists():
        return []
    return [t.strip().lower() for t in path.read_text(encoding="utf-8").splitlines()
            if t.strip() and not t.lstrip().startswith("#")]


def hits_in(text: str, terms: list[str]) -> list[str]:
    low = text.lower()
    joined = None
    found = []
    for term in terms:
        if LATIN_TERM.fullmatch(term):
            key = "".join(TOKEN.findall(term))
            if not key:
                continue
            if joined is None:
                toks = TOKEN.findall(low)
                joined = {"".join(toks[i:i + n]) for n in (1, 2, 3) for i in range(len(toks) - n + 1)}
            if key in joined:
                found.append(term)
        elif term in low:
            found.append(term)
    return found


def scan(terms: list[str]) -> dict[str, list[str]]:
    report: dict[str, list[str]] = {}
    for path in repo_files():
        rel = path.relative_to(ROOT).as_posix()
        found = hits_in(rel, terms)
        text = read_text(path)
        if text is not None:
            found += hits_in(text, terms)
            found += [e for e in EMAIL_RE.findall(text) if not email_allowed(e)]
        if found:
            report[rel] = sorted(set(found))
    return report


def test_matcher_catches_spelling_variants():
    terms = ["acme star", "甲乙丙"]
    for text in ("AcmeStar Pte. Ltd.", "acme star", "ACME-STAR", "签约主体甲乙丙科技"):
        assert hits_in(text, terms), text
    assert hits_in("acme stars, transport and sporting goods", terms + ["sport"]) == []


def test_email_rule():
    assert email_allowed("legal@apexcloud.example.sg")
    assert not email_allowed("someone" + "@realcorp.com")


def test_no_private_folders_tracked():
    tracked = [p.relative_to(ROOT).parts[0] for p in repo_files()]
    assert not set(tracked) & set(PRIVATE_DIRS)


def test_no_real_email_addresses():
    report = scan([])
    assert not report, f"Non-placeholder e-mail addresses: {report}"


def test_repository_has_no_company_info():
    terms = load_terms()
    if not terms:
        pytest.skip("no local term list (private_config/sensitive_terms.txt); generic rules still ran")
    report = scan(terms)
    assert not report, "Company-specific terms found (file: terms):\n" + "\n".join(
        f"  {k}: {v}" for k, v in sorted(report.items()))


if __name__ == "__main__":
    terms = load_terms()
    print(f"term list: {TERMS_FILE if terms else 'none'} ({len(terms)} terms)")
    r = scan(terms)
    print("\n".join(f"{k}: {v}" for k, v in sorted(r.items())) or "clean")
