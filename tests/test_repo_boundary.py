# Copyright 2026 Eri Santos (https://www.linkedin.com/in/eri-santos-mba-pmp-71a24b14/)
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Public repository boundary, secret-exclusion, and local-path leak guards."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
GIT_BIN = shutil.which("git") or "/usr/bin/git"

FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MD_REF_DEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?([^>\s]+)>?", re.MULTILINE)
HTML_HREF_RE = re.compile(r'<a\b[^>]*?\bhref=["\']([^"\']+)["\']', re.IGNORECASE)
HTML_SRC_RE = re.compile(r'<img\b[^>]*?\bsrc=["\']([^"\']+)["\']', re.IGNORECASE)

HARNESS_DIR_PREFIXES = (
    ".gemini/",
    ".agents/",
    "_agents/",
    "docs/guides/",
    "docs/url-manifests/",
)
HARNESS_ROOT_FILES = frozenset({"AGENTS.md", "GEMINI.md", "CLAUDE.md"})

RULE_C_NEEDLES: tuple[tuple[str, str], ...] = (
    ("corp_email_domain", "@" + "google" + ".com"),
    ("overlay_dir", "battle" + "-" + "overlays"),
    ("jetski_state_dir", "/." + "gemini/" + "jetski/"),
)

RULE_D_NEEDLES: tuple[tuple[str, str], ...] = (
    ("workstation_abs_prefix", "/" + "usr/" + "local/" + "google/"),
    ("workstation_tilde_prefix", "~/" + "repos" + "-dev/"),
    ("file_scheme_uri", "file:" + "//"),
    ("nlm_unavailable_banner", "NotebookLM " + "Grounding " + "Unavailable"),
    ("nlm_login_cmd", "notebooklm " + "login"),
)


def _repo_files(repo_root: Path) -> list[str]:
    if not (repo_root / ".git").exists():
        pytest.skip("Repository .git metadata not present in archive export")
    out = subprocess.run(
        [GIT_BIN, "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=repo_root,
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8")
    files = [rel for rel in out.split("\0") if rel]
    assert files, "Expected at least one tracked or non-ignored file in repository"
    return files


def test_rule_a_no_tracked_secrets_locks_or_dbs() -> None:
    violations: list[str] = []
    for rel in _repo_files(REPO_ROOT):
        p = Path(rel)
        if (
            (p.name == ".env" or (p.name.startswith(".env.") and p.name != ".env.example"))
            or p.name == "uv.lock"
            or p.suffix in {".db", ".sqlite3"}
            or ".venv" in p.parts
        ):
            violations.append(f"{rel}: prohibited secret, lockfile, database, or venv entry")
    assert violations == []


def test_rule_b_no_relative_links_into_private_harness() -> None:
    violations: list[str] = []
    root_resolved = REPO_ROOT.resolve()
    for rel in _repo_files(REPO_ROOT):
        if not rel.endswith(".md") or rel.startswith("tests/"):
            continue
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        cleaned = INLINE_CODE_RE.sub("", FENCED_CODE_RE.sub("", path.read_text(encoding="utf-8")))
        for regex in (MD_LINK_RE, MD_REF_DEF_RE, HTML_HREF_RE, HTML_SRC_RE):
            for match in regex.finditer(cleaned):
                raw = match.group(1).strip().strip("<>")
                if not raw or raw.startswith(
                    ("#", "http://", "https://", "mailto:", "data:", "javascript:", "file://")
                ):
                    continue
                target_part = raw.split("#", 1)[0].split("?", 1)[0]
                if not target_part:
                    continue
                resolved = (path.resolve().parent / target_part).resolve()
                try:
                    rel_target = resolved.relative_to(root_resolved).as_posix()
                except ValueError:
                    continue
                if rel_target in HARNESS_ROOT_FILES or any(
                    rel_target == prefix.rstrip("/") or rel_target.startswith(prefix)
                    for prefix in HARNESS_DIR_PREFIXES
                ):
                    violations.append(f"{rel}: link {raw!r} resolves to private path {rel_target!r}")
    assert violations == []


def test_rule_c_no_account_identity_or_overlay_leaks() -> None:
    violations: list[str] = []
    for rel in _repo_files(REPO_ROOT):
        if rel.startswith("tests/"):
            continue
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for label, needle in RULE_C_NEEDLES:
            count = (text.lower() if label == "corp_email_domain" else text).count(needle)
            if count:
                violations.append(f"{rel}: {count} occurrence(s) of {label}")
    assert violations == []


def test_rule_d_no_workstation_paths_or_grounding_banners() -> None:
    violations: list[str] = []
    for rel in _repo_files(REPO_ROOT):
        if rel.startswith("tests/"):
            continue
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for label, needle in RULE_D_NEEDLES:
            count = text.count(needle)
            if count:
                violations.append(f"{rel}: {count} occurrence(s) of {label}")
    assert violations == []
