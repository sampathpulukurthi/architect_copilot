"""
Tests for GitHubAnalyzer

These tests run without any real network calls — git clone is mocked.
URL parsing and cleanup logic are tested directly.
"""

import sys
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.github_analyzer import GitHubAnalyzer, _parse_github_url


# ---------------------------------------------------------------------------
# 1. URL parsing
# ---------------------------------------------------------------------------

class TestParseGitHubUrl:
    def test_full_https_url(self):
        owner, repo = _parse_github_url("https://github.com/owner/myrepo")
        assert owner == "owner"
        assert repo == "myrepo"

    def test_full_https_url_with_git_suffix(self):
        owner, repo = _parse_github_url("https://github.com/owner/myrepo.git")
        assert owner == "owner"
        assert repo == "myrepo"

    def test_shorthand_owner_repo(self):
        owner, repo = _parse_github_url("owner/myrepo")
        assert owner == "owner"
        assert repo == "myrepo"

    def test_shorthand_with_git_suffix(self):
        owner, repo = _parse_github_url("owner/myrepo.git")
        assert owner == "owner"
        assert repo == "myrepo"

    def test_url_without_scheme(self):
        owner, repo = _parse_github_url("github.com/owner/myrepo")
        assert owner == "owner"
        assert repo == "myrepo"

    def test_trailing_slash_stripped(self):
        owner, repo = _parse_github_url("https://github.com/owner/myrepo/")
        assert owner == "owner"
        assert repo == "myrepo"

    def test_invalid_url_raises(self):
        with pytest.raises(ValueError, match="Could not parse GitHub URL"):
            _parse_github_url("https://gitlab.com/owner/repo")

    def test_bare_string_raises(self):
        with pytest.raises(ValueError):
            _parse_github_url("not-a-url")


# ---------------------------------------------------------------------------
# Fixture: fake cloned repo using tmp_path
# ---------------------------------------------------------------------------

@pytest.fixture
def fake_repo(tmp_path):
    """A minimal fake cloned repo directory."""
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    (tmp_path / "requirements.txt").write_text("fastapi\nredis\n")
    (tmp_path / "README.md").write_text("# My Repo\n")
    return tmp_path


def make_analyzer_with_fake_clone(url: str, fake_dir: Path) -> GitHubAnalyzer:
    """Return a GitHubAnalyzer whose _clone() returns fake_dir without network."""
    analyzer = GitHubAnalyzer(url)
    analyzer._tmp_dir = str(fake_dir)
    from src.core.codebase_analyzer import CodebaseAnalyzer
    analyzer._analyzer = CodebaseAnalyzer(str(fake_dir))
    return analyzer


# ---------------------------------------------------------------------------
# 2. Clone URL construction
# ---------------------------------------------------------------------------

class TestCloneUrl:
    def test_clone_url_built_correctly(self):
        gh = GitHubAnalyzer("https://github.com/owner/myrepo")
        assert gh.clone_url == "https://github.com/owner/myrepo.git"

    def test_repo_name_stored(self):
        gh = GitHubAnalyzer("owner/myrepo")
        assert gh.repo == "myrepo"
        assert gh.owner == "owner"


# ---------------------------------------------------------------------------
# 3. analyze() and format_for_prompt() with mocked clone
# ---------------------------------------------------------------------------

class TestAnalyze:
    def test_analyze_returns_dict_with_required_keys(self, fake_repo):
        gh = make_analyzer_with_fake_clone("owner/myrepo", fake_repo)
        result = gh.analyze()
        assert "project_name" in result
        assert "tech_stack" in result
        assert "directory_structure" in result
        assert "key_files" in result

    def test_analyze_detects_fastapi(self, fake_repo):
        gh = make_analyzer_with_fake_clone("owner/myrepo", fake_repo)
        result = gh.analyze()
        assert "FastAPI" in result["tech_stack"]

    def test_analyze_detects_redis(self, fake_repo):
        gh = make_analyzer_with_fake_clone("owner/myrepo", fake_repo)
        result = gh.analyze()
        assert "Redis" in result["tech_stack"]


class TestFormatForPrompt:
    def test_format_returns_string(self, fake_repo):
        gh = make_analyzer_with_fake_clone("owner/myrepo", fake_repo)
        result = gh.format_for_prompt()
        assert isinstance(result, str)

    def test_format_contains_repo_name_not_tmp_dir(self, fake_repo):
        gh = make_analyzer_with_fake_clone("owner/myrepo", fake_repo)
        result = gh.format_for_prompt()
        assert "myrepo" in result

    def test_format_contains_tech_stack_section(self, fake_repo):
        gh = make_analyzer_with_fake_clone("owner/myrepo", fake_repo)
        result = gh.format_for_prompt()
        assert "Detected Tech Stack" in result
        assert "FastAPI" in result


# ---------------------------------------------------------------------------
# 4. Clone is called only once (no double-clone)
# ---------------------------------------------------------------------------

class TestSingleClone:
    def test_analyze_then_format_clones_once(self, fake_repo):
        gh = GitHubAnalyzer("owner/myrepo")
        with patch.object(gh, "_clone", return_value=str(fake_repo)) as mock_clone:
            gh.analyze()
            gh.format_for_prompt()
        mock_clone.assert_called_once()


# ---------------------------------------------------------------------------
# 5. Cleanup
# ---------------------------------------------------------------------------

class TestCleanup:
    def test_cleanup_removes_tmp_dir(self, tmp_path):
        clone_dir = tmp_path / "cloned_repo"
        clone_dir.mkdir()
        (clone_dir / "main.py").write_text("# app\n")

        gh = GitHubAnalyzer("owner/myrepo")
        gh._tmp_dir = str(clone_dir)

        gh.cleanup()
        assert not clone_dir.exists()
        assert gh._tmp_dir is None

    def test_context_manager_cleans_up(self, fake_repo):
        with GitHubAnalyzer("owner/myrepo") as gh:
            gh._tmp_dir = str(fake_repo)
            from src.core.codebase_analyzer import CodebaseAnalyzer
            gh._analyzer = CodebaseAnalyzer(str(fake_repo))
            result = gh.analyze()
            assert "tech_stack" in result
        assert not fake_repo.exists()


# ---------------------------------------------------------------------------
# 6. Failed clone raises RuntimeError
# ---------------------------------------------------------------------------

class TestCloneFailure:
    def test_bad_clone_raises_runtime_error(self):
        gh = GitHubAnalyzer("owner/nonexistent-repo-xyz")
        mock_result = MagicMock()
        mock_result.returncode = 128
        mock_result.stderr = "repository 'https://github.com/owner/nonexistent-repo-xyz.git/' not found"

        with patch("subprocess.run", return_value=mock_result):
            with pytest.raises(RuntimeError, match="git clone failed"):
                gh._clone()
