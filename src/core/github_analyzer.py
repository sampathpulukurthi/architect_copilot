"""
GitHub Analyzer - Clones a public GitHub repository to a temp directory
and delegates analysis to CodebaseAnalyzer.
"""

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from src.core.codebase_analyzer import CodebaseAnalyzer


def _parse_github_url(url: str) -> tuple[str, str, str | None]:
    """
    Extract (owner, repo, subfolder) from various GitHub URL formats:
      https://github.com/owner/repo
      https://github.com/owner/repo.git
      https://github.com/owner/repo/tree/main/path/to/subfolder
      github.com/owner/repo
      owner/repo  (shorthand)
    Returns (owner, repo, subfolder_path_or_None).
    """
    url = url.strip().rstrip("/")

    # Shorthand: owner/repo
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", url):
        owner, repo = url.split("/")
        return owner, repo.removesuffix(".git"), None

    # Full URL — capture optional /tree/<branch>/<subfolder>
    match = re.search(
        r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)"
        r"(?:/tree/[^/]+/(.+))?",
        url,
    )
    if not match:
        raise ValueError(
            f"Could not parse GitHub URL: '{url}'\n"
            "Expected formats: https://github.com/owner/repo  or  owner/repo"
        )
    owner = match.group(1)
    repo = match.group(2).removesuffix(".git")
    subfolder = match.group(3)  # None if no /tree/... path
    return owner, repo, subfolder


class GitHubAnalyzer:
    """
    Clones a public GitHub repository into a temporary directory,
    analyzes it with CodebaseAnalyzer, and cleans up afterwards.
    """

    def __init__(self, github_url: str):
        self.github_url = github_url
        self.owner, self.repo, self.subfolder = _parse_github_url(github_url)
        self.clone_url = f"https://github.com/{self.owner}/{self.repo}.git"
        self._tmp_dir: str | None = None
        self._analyzer: CodebaseAnalyzer | None = None

    def _clone(self) -> str:
        """Clone the repo into a temp directory and return the path."""
        tmp = tempfile.mkdtemp(prefix=f"arch_viz_{self.repo}_")
        print(f"   Cloning {self.clone_url} → {tmp}")
        result = subprocess.run(
            ["git", "clone", "--depth", "1", self.clone_url, tmp],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            shutil.rmtree(tmp, ignore_errors=True)
            raise RuntimeError(
                f"git clone failed:\n{result.stderr.strip()}"
            )
        return tmp

    def _ensure_cloned(self) -> None:
        """Clone the repo once; subsequent calls are no-ops."""
        if self._tmp_dir is None:
            self._tmp_dir = self._clone()
            # If a subfolder was specified in the URL, analyze only that directory
            analyze_path = self._tmp_dir
            if self.subfolder:
                subfolder_path = Path(self._tmp_dir) / self.subfolder
                if subfolder_path.is_dir():
                    analyze_path = str(subfolder_path)
                    print(f"   Scoping analysis to subfolder: {self.subfolder}")
                else:
                    print(f"   ⚠️  Subfolder '{self.subfolder}' not found in repo, analyzing root instead")
            self._analyzer = CodebaseAnalyzer(analyze_path)

    def analyze(self) -> dict:
        """Clone (once), analyze, and return the summary dict."""
        self._ensure_cloned()
        return self._analyzer.analyze()

    def format_for_prompt(self) -> str:
        """Clone (once), analyze, and return a prompt-ready string."""
        self._ensure_cloned()
        result = self._analyzer.format_for_prompt()
        # Patch project name to use repo/subfolder instead of the temp dir name
        project_label = f"{self.repo}/{self.subfolder}" if self.subfolder else self.repo
        result = result.replace(
            f"## Project: {Path(self._analyzer.project_path).name}",
            f"## Project: {project_label}",
        )
        return result

    def cleanup(self) -> None:
        """Remove the cloned temp directory."""
        if self._tmp_dir:
            shutil.rmtree(self._tmp_dir, ignore_errors=True)
            self._tmp_dir = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.cleanup()
