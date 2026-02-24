"""
Codebase Analyzer - Scans a project directory and extracts architecture-relevant information
to feed into the AI diagram generator.
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional


SKIP_DIRS = {
    "__pycache__", ".git", ".venv", "venv", "env", "node_modules",
    ".idea", ".vscode", "dist", "build", ".pytest_cache", "*.egg-info",
    "arch_env", "interview_env", "rag_eval_env",
}

TEXT_EXTENSIONS = {
    ".py", ".ts", ".js", ".tsx", ".jsx", ".java", ".go", ".rs",
    ".tf", ".bicep", ".json", ".yaml", ".yml", ".toml", ".md",
    ".env.example", ".txt", ".sh", ".dockerfile",
}

MAX_FILE_SIZE_BYTES = 30_000
MAX_FILES_TO_READ = 20


class CodebaseAnalyzer:
    def __init__(self, project_path: str):
        self.project_path = Path(project_path).resolve()
        if not self.project_path.exists():
            raise FileNotFoundError(f"Project path not found: {project_path}")

    def analyze(self) -> Dict:
        """
        Analyze the project and return a structured summary dict.
        """
        structure = self._get_directory_structure()
        key_files = self._read_key_files()
        tech_stack = self._detect_tech_stack(key_files)
        summary = self._build_summary(structure, key_files, tech_stack)
        return summary

    def _get_directory_structure(self, max_depth: int = 4) -> List[str]:
        """Return a flat list of relative file paths (tree-like)."""
        lines = []
        base = self.project_path

        def _walk(path: Path, depth: int, prefix: str):
            if depth > max_depth:
                return
            try:
                entries = sorted(path.iterdir(), key=lambda e: (e.is_file(), e.name))
            except PermissionError:
                return
            for entry in entries:
                if entry.name in SKIP_DIRS or entry.name.startswith("."):
                    continue
                rel = entry.relative_to(base)
                lines.append(f"{prefix}{entry.name}{'/' if entry.is_dir() else ''}")
                if entry.is_dir():
                    _walk(entry, depth + 1, prefix + "  ")

        _walk(base, 0, "")
        return lines

    def _read_key_files(self) -> Dict[str, str]:
        """Read content of the most architecturally relevant files."""
        priority_names = [
            "README.md", "requirements.txt", "package.json", "pyproject.toml",
            "setup.py", "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
            ".env.example", "config.py", "settings.py", "main.py", "app.py",
            "server.py", "index.py", "manage.py",
        ]

        collected: Dict[str, str] = {}
        base = self.project_path

        # First pass: priority files by name
        for name in priority_names:
            for match in base.rglob(name):
                if any(skip in match.parts for skip in SKIP_DIRS):
                    continue
                rel = str(match.relative_to(base))
                content = self._safe_read(match)
                if content:
                    collected[rel] = content
                if len(collected) >= MAX_FILES_TO_READ:
                    break
            if len(collected) >= MAX_FILES_TO_READ:
                break

        # Second pass: remaining .py / .ts / .tf files not yet collected
        if len(collected) < MAX_FILES_TO_READ:
            for ext in [".py", ".ts", ".tf", ".bicep"]:
                for match in base.rglob(f"*{ext}"):
                    if any(skip in match.parts for skip in SKIP_DIRS):
                        continue
                    rel = str(match.relative_to(base))
                    if rel not in collected:
                        content = self._safe_read(match)
                        if content:
                            collected[rel] = content
                    if len(collected) >= MAX_FILES_TO_READ:
                        break
                if len(collected) >= MAX_FILES_TO_READ:
                    break

        return collected

    def _safe_read(self, path: Path) -> Optional[str]:
        """Read a file safely, truncating if too large."""
        try:
            if path.stat().st_size > MAX_FILE_SIZE_BYTES:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read(MAX_FILE_SIZE_BYTES)
                return content + "\n... [truncated]"
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            return None

    def _detect_tech_stack(self, key_files: Dict[str, str]) -> List[str]:
        """Detect technologies from file names and content."""
        stack = set()
        all_content = " ".join(key_files.values()).lower()
        file_names = " ".join(key_files.keys()).lower()

        checks = {
            "FastAPI": "fastapi",
            "Flask": "flask",
            "Django": "django",
            "Streamlit": "streamlit",
            "React": "react",
            "Next.js": "next",
            "OpenAI": "openai",
            "LangChain": "langchain",
            "LangGraph": "langgraph",
            "Deepgram": "deepgram",
            "PostgreSQL": "postgresql",
            "SQLite": "sqlite",
            "Redis": "redis",
            "MongoDB": "mongodb",
            "Chroma": "chroma",
            "Pinecone": "pinecone",
            "Azure": "azure",
            "AWS": "boto3",
            "Docker": "docker",
            "Terraform": ".tf",
            "Bicep": ".bicep",
            "WebSocket": "websocket",
            "REST API": "fastapi\nflask\ndjango",
        }

        for tech, keyword in checks.items():
            if keyword in all_content or keyword in file_names:
                stack.add(tech)

        return sorted(stack)

    def _build_summary(
        self,
        structure: List[str],
        key_files: Dict[str, str],
        tech_stack: List[str],
    ) -> Dict:
        """Build the final summary dict to pass to the AI."""
        files_content = []
        for rel_path, content in key_files.items():
            files_content.append(f"### File: {rel_path}\n```\n{content}\n```")

        return {
            "project_name": self.project_path.name,
            "project_path": str(self.project_path),
            "tech_stack": tech_stack,
            "directory_structure": "\n".join(structure),
            "key_files": "\n\n".join(files_content),
        }

    def format_for_prompt(self) -> str:
        """Return a formatted string ready to embed in an LLM prompt."""
        data = self.analyze()
        return f"""
## Project: {data['project_name']}

## Detected Tech Stack
{', '.join(data['tech_stack']) if data['tech_stack'] else 'Unknown'}

## Directory Structure
```
{data['directory_structure']}
```

## Key Files
{data['key_files']}
""".strip()
