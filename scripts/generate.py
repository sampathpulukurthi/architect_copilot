#!/usr/bin/env python3
"""
arch-viz-toolkit: AI-Powered Architecture Diagram Generator

Usage:
  # From a natural language description (inline):
  python scripts/generate.py --description "A FastAPI backend with PostgreSQL and Redis cache" --name my_app

  # From a text file description:
  python scripts/generate.py --file path/to/description.txt --name my_app

  # From a codebase path:
  python scripts/generate.py --path /path/to/your/project --name my_app

  # From a GitHub repository URL:
  python scripts/generate.py --github https://github.com/owner/repo --name my_app

  # Auto-run the generated script after saving:
  python scripts/generate.py --file path/to/description.txt --name my_app --run
"""

import argparse
import sys
from pathlib import Path

# Allow imports from src/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.ai_generator import AIDiagramGenerator
from src.core.codebase_analyzer import CodebaseAnalyzer
from src.core.github_analyzer import GitHubAnalyzer


def parse_args():
    parser = argparse.ArgumentParser(
        description="AI-Powered Architecture Diagram Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--description", "-d",
        type=str,
        help="Natural language description of the architecture to diagram",
    )
    source.add_argument(
        "--file", "-f",
        type=str,
        help="Path to a .txt file containing the project description",
    )
    source.add_argument(
        "--path", "-p",
        type=str,
        help="Path to a project directory to analyze and diagram",
    )
    source.add_argument(
        "--github", "-g",
        type=str,
        help="GitHub repository URL or owner/repo shorthand to clone and diagram",
    )

    parser.add_argument(
        "--name", "-n",
        type=str,
        required=True,
        help="Output diagram name (used as filename, e.g. my_app → output/my_app.png)",
    )
    parser.add_argument(
        "--type", "-t",
        type=str,
        choices=["architecture", "sequence"],
        default="architecture",
        help="Diagram type: 'architecture' (default, PNG via diagrams lib) or 'sequence' (Mermaid .md file)",
    )
    parser.add_argument(
        "--model", "-m",
        type=str,
        default="gpt-4o-mini",
        help="OpenAI model to use (default: gpt-4o-mini, use gpt-4o for complex repos)",
    )
    parser.add_argument(
        "--run", "-r",
        action="store_true",
        help="Automatically execute the generated diagram script after saving",
    )
    parser.add_argument(
        "--script-output", "-s",
        type=str,
        default=None,
        help="Where to save the generated Python script (default: scripts/generated/<name>_diagram.py)",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="OpenAI API key (overrides OPENAI_API_KEY env var / .env file)",
    )

    return parser.parse_args()


def main():
    args = parse_args()

    # Determine script output path
    script_output = args.script_output
    if not script_output:
        script_dir = Path(__file__).parent / "generated"
        script_dir.mkdir(exist_ok=True)
        script_output = str(script_dir / f"{args.name}_diagram.py")

    # Ensure output/ directory exists at project root
    output_dir = Path(__file__).resolve().parent.parent / "output"
    output_dir.mkdir(exist_ok=True)

    diagram_type = args.type
    is_sequence = diagram_type == "sequence"

    print(f"🎨 Diagram type: {diagram_type}")

    # Initialize AI generator
    try:
        generator = AIDiagramGenerator(api_key=args.api_key, model=args.model)
    except ValueError as e:
        print(f"❌ {e}")
        sys.exit(1)

    # Generate diagram
    if args.description:
        print(f"📝 Generating diagram from description...")
        print(f"   Description: {args.description[:80]}{'...' if len(args.description) > 80 else ''}")
        script = generator.generate_from_description(args.description, args.name, diagram_type=diagram_type)

    elif args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            print(f"❌ Description file not found: {args.file}")
            sys.exit(1)
        description = file_path.read_text(encoding="utf-8").strip()
        if not description:
            print(f"❌ Description file is empty: {args.file}")
            sys.exit(1)
        print(f"📄 Reading description from: {args.file}")
        print(f"   Preview: {description[:80]}{'...' if len(description) > 80 else ''}")
        script = generator.generate_from_description(description, args.name, diagram_type=diagram_type)

    elif args.path:
        print(f"🔍 Analyzing codebase: {args.path}")
        try:
            analyzer = CodebaseAnalyzer(args.path)
            summary = analyzer.format_for_prompt()
        except FileNotFoundError as e:
            print(f"❌ {e}")
            sys.exit(1)

        print(f"   Detected tech stack: {', '.join(analyzer.analyze()['tech_stack']) or 'Unknown'}")
        script = generator.generate_from_codebase(summary, args.name, diagram_type=diagram_type)

    elif args.github:
        print(f"🐙 Fetching GitHub repository: {args.github}")
        try:
            with GitHubAnalyzer(args.github) as gh:
                data = gh.analyze()
                summary = gh.format_for_prompt()
                print(f"   Detected tech stack: {', '.join(data.get('tech_stack', [])) or 'Unknown'}")
                script = generator.generate_from_codebase(summary, args.name, diagram_type=diagram_type)
        except (ValueError, RuntimeError) as e:
            print(f"❌ {e}")
            sys.exit(1)

    # Save output
    if is_sequence:
        # Save Mermaid diagram as a .md file
        mermaid_output = output_dir / f"{args.name}_sequence.md"
        mermaid_content = f"# {args.name} - Sequence Diagram\n\n```mermaid\n{script}\n```\n"
        mermaid_output.write_text(mermaid_content, encoding="utf-8")
        print(f"\n✅ Mermaid sequence diagram saved: {mermaid_output}")
        print(f"   Open in GitHub or any Mermaid-compatible viewer to render.")
        print(f"\n📄 Preview:")
        print("-" * 50)
        for line in script.splitlines()[:30]:
            print(line)
        print("-" * 50)
    else:
        # Save the generated Python script
        saved_path = generator.save_script(script, script_output)
        print(f"\n📄 Generated script preview (first 20 lines):")
        print("-" * 50)
        for line in script.splitlines()[:20]:
            print(line)
        print("-" * 50)

        # Optionally run it
        if args.run:
            print(f"\n🚀 Running generated script...")
            success = generator.execute_script(saved_path)
            if success:
                print(f"\n✅ Diagram generated successfully!")
                print(f"   Check the output/ directory for PNG, DOT, and Draw.io files.")
            else:
                print(f"\n⚠️  Script ran with errors. Check the output above.")
                print(f"   You can manually edit and re-run: {saved_path}")
        else:
            print(f"\n✅ Script saved. To generate the diagram, run:")
            print(f"   python {saved_path}")


if __name__ == "__main__":
    main()
