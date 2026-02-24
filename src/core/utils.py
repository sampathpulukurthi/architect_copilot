import subprocess
from pathlib import Path


def convert_dot_to_drawio(dot_file: str, drawio_file: str = None) -> str:
    """Convert a GraphViz DOT file to Draw.io format."""
    dot_path = Path(dot_file)
    if not dot_path.exists():
        raise FileNotFoundError(f"DOT file not found: {dot_file}")

    if drawio_file is None:
        drawio_file = str(dot_path.with_suffix(".drawio"))

    result = subprocess.run(
        ["graphviz2drawio", str(dot_path), "-o", drawio_file],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(f"graphviz2drawio failed: {result.stderr}")

    return drawio_file


def ensure_output_dir(output_dir: str = "output") -> Path:
    """Ensure the output directory exists and return its Path."""
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def print_generated_files(*files: str):
    """Print a summary of generated files."""
    print("\nGenerated files:")
    for f in files:
        print(f"  - {f}")
