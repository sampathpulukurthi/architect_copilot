"""
Tests for CodebaseAnalyzer

These tests run without any OpenAI API calls — they exercise the directory
scanning, tech stack detection, and prompt formatting logic.
"""

import sys
import os
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.codebase_analyzer import CodebaseAnalyzer


# ---------------------------------------------------------------------------
# Fixtures — build temporary project directories for testing
# ---------------------------------------------------------------------------

@pytest.fixture
def simple_fastapi_project(tmp_path):
    """A minimal FastAPI + PostgreSQL project."""
    (tmp_path / "main.py").write_text(
        "from fastapi import FastAPI\nimport psycopg2\napp = FastAPI()\n"
    )
    (tmp_path / "requirements.txt").write_text(
        "fastapi\npostgresql\nredis\n"
    )
    (tmp_path / "README.md").write_text("# My FastAPI App\n")
    return tmp_path


@pytest.fixture
def react_node_project(tmp_path):
    """A React frontend + Node backend project."""
    (tmp_path / "package.json").write_text(
        '{"dependencies": {"react": "^18.0.0", "express": "^4.0.0"}}\n'
    )
    (tmp_path / "index.js").write_text(
        "const express = require('express');\nconst app = express();\n"
    )
    return tmp_path


@pytest.fixture
def project_with_skip_dirs(tmp_path):
    """Project with directories that should be skipped."""
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\n")
    node_modules = tmp_path / "node_modules"
    node_modules.mkdir()
    (node_modules / "some_package.py").write_text("# should be skipped\n")
    venv = tmp_path / "venv"
    venv.mkdir()
    (venv / "site.py").write_text("# should be skipped\n")
    return tmp_path


# ---------------------------------------------------------------------------
# 1. Initialization
# ---------------------------------------------------------------------------

class TestInit:
    def test_raises_on_nonexistent_path(self):
        with pytest.raises(FileNotFoundError):
            CodebaseAnalyzer("/nonexistent/path/that/does/not/exist")

    def test_accepts_valid_path(self, tmp_path):
        analyzer = CodebaseAnalyzer(str(tmp_path))
        assert analyzer.project_path == tmp_path.resolve()


# ---------------------------------------------------------------------------
# 2. Tech stack detection
# ---------------------------------------------------------------------------

class TestTechStackDetection:
    def test_detects_fastapi(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert "FastAPI" in result["tech_stack"]

    def test_detects_redis(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert "Redis" in result["tech_stack"]

    def test_detects_react(self, react_node_project):
        analyzer = CodebaseAnalyzer(str(react_node_project))
        result = analyzer.analyze()
        assert "React" in result["tech_stack"]

    def test_detects_postgresql(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert "PostgreSQL" in result["tech_stack"]

    def test_empty_project_has_no_stack(self, tmp_path):
        analyzer = CodebaseAnalyzer(str(tmp_path))
        result = analyzer.analyze()
        assert result["tech_stack"] == []

    def test_tech_stack_is_sorted(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert result["tech_stack"] == sorted(result["tech_stack"])


# ---------------------------------------------------------------------------
# 3. Directory structure
# ---------------------------------------------------------------------------

class TestDirectoryStructure:
    def test_lists_files_in_structure(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert "main.py" in result["directory_structure"]
        assert "requirements.txt" in result["directory_structure"]

    def test_skips_node_modules(self, project_with_skip_dirs):
        analyzer = CodebaseAnalyzer(str(project_with_skip_dirs))
        result = analyzer.analyze()
        assert "node_modules" not in result["directory_structure"]

    def test_skips_venv(self, project_with_skip_dirs):
        analyzer = CodebaseAnalyzer(str(project_with_skip_dirs))
        result = analyzer.analyze()
        assert "venv" not in result["directory_structure"]

    def test_skips_hidden_directories(self, tmp_path):
        (tmp_path / ".git").mkdir()
        (tmp_path / ".git" / "config").write_text("[core]\n")
        (tmp_path / "main.py").write_text("# app\n")
        analyzer = CodebaseAnalyzer(str(tmp_path))
        result = analyzer.analyze()
        assert ".git" not in result["directory_structure"]


# ---------------------------------------------------------------------------
# 4. Key file reading
# ---------------------------------------------------------------------------

class TestKeyFileReading:
    def test_reads_requirements_txt(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert any("requirements.txt" in k for k in result["key_files"].split("###"))

    def test_reads_readme(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert "README.md" in result["key_files"]

    def test_truncates_large_files(self, tmp_path):
        large_file = tmp_path / "main.py"
        large_file.write_text("x = 1\n" * 10_000)
        analyzer = CodebaseAnalyzer(str(tmp_path))
        result = analyzer.analyze()
        assert "[truncated]" in result["key_files"]

    def test_skips_files_in_skip_dirs(self, project_with_skip_dirs):
        analyzer = CodebaseAnalyzer(str(project_with_skip_dirs))
        result = analyzer.analyze()
        assert "node_modules" not in result["key_files"]


# ---------------------------------------------------------------------------
# 5. Summary structure
# ---------------------------------------------------------------------------

class TestSummaryStructure:
    def test_summary_has_required_keys(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert "project_name" in result
        assert "project_path" in result
        assert "tech_stack" in result
        assert "directory_structure" in result
        assert "key_files" in result

    def test_project_name_matches_folder(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        result = analyzer.analyze()
        assert result["project_name"] == simple_fastapi_project.name


# ---------------------------------------------------------------------------
# 6. format_for_prompt
# ---------------------------------------------------------------------------

class TestFormatForPrompt:
    def test_output_is_string(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        prompt = analyzer.format_for_prompt()
        assert isinstance(prompt, str)

    def test_contains_project_name(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        prompt = analyzer.format_for_prompt()
        assert simple_fastapi_project.name in prompt

    def test_contains_tech_stack_section(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        prompt = analyzer.format_for_prompt()
        assert "Detected Tech Stack" in prompt
        assert "FastAPI" in prompt

    def test_contains_directory_structure_section(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        prompt = analyzer.format_for_prompt()
        assert "Directory Structure" in prompt

    def test_contains_key_files_section(self, simple_fastapi_project):
        analyzer = CodebaseAnalyzer(str(simple_fastapi_project))
        prompt = analyzer.format_for_prompt()
        assert "Key Files" in prompt
