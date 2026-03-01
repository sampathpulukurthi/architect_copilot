# arch-viz-toolkit

A language-agnostic toolkit for generating architecture diagrams from infrastructure-as-code (Terraform, Bicep, ARM) and application codebases, with AI-assisted diagram generation and export to PNG, DOT, and Draw.io formats.


## 📁 Project Structure

```
arch-viz-toolkit/
├── src/                        # Core source code
│   ├── core/                   # Shared utilities and base classes
│   │   └── utils.py            # DOT→Draw.io conversion, output helpers
│   ├── parsers/                # Infrastructure parsers
│   │   └── azure_export_parser.py  # Azure JSON export parser
│   ├── generators/             # Diagram generators
│   │   └── azure_generator.py  # Azure network flow diagram generator
│   └── config/                 # Shared configuration
│       ├── styles.py           # Colors, graph/node/edge attributes
│       └── icons.py            # Resource type → diagram icon mappings
│
├── examples/                   # Ready-to-run example scripts
│   ├── azure/                  # Azure infrastructure diagrams
│   │   ├── contoso_architecture.py
│   │   └── bicep_iis_sql_diagram.py
│   └── applications/           # Application architecture diagrams
│       └── interview_copilot_diagram.py
│
├── templates/                  # Example description files (use with --file)
│   └── azure_three_tier.txt    # Azure 3-tier web app example
├── output/                     # Generated diagrams (PNG, DOT, Draw.io)
├── tests/                      # Unit tests
├── scripts/                    # Utility/automation scripts
└── requirements.txt            # Python dependencies
```

## 🚀 Quick Start

### 1. Prerequisites

Install Graphviz system library (required for `pygraphviz`):
```bash
# macOS
brew install graphviz

# Ubuntu/Debian
sudo apt-get install graphviz graphviz-dev
```

### 2. Set Up Virtual Environment

```bash
python3 -m venv arch_env
source arch_env/bin/activate  # Windows: arch_env\Scripts\activate
```

### 3. Install Python Dependencies

On macOS, `pygraphviz` needs Graphviz paths explicitly:
```bash
pip install --config-settings="--global-option=build_ext" \
            --config-settings="--global-option=-I$(brew --prefix graphviz)/include" \
            --config-settings="--global-option=-L$(brew --prefix graphviz)/lib" pygraphviz
pip install -r requirements.txt
```

### 4. Run an Example

```bash
python examples/azure/contoso_architecture.py
```

Generated files will appear in the `output/` directory.

## 🛠️ Features

- **AI-Powered Diagram Generation** from descriptions, codebases, or GitHub repos
- **Architecture Diagrams** — layered PNG diagrams via the `diagrams` library, exported as PNG, DOT, and Draw.io
- **Sequence Diagrams** — Mermaid `.md` files that render natively in GitHub READMEs and VSCode
- **Multiple Input Sources**: inline text, description files, local codebase paths, GitHub URLs
- **Model Selection**: `gpt-4o-mini` (default, cheap) or `gpt-4o` (for complex repos)
- **Self-Healing Script Generation**: auto-retries with LLM fixes up to 3 times, graceful failure messages
- **Auto-Download Framework Logos**: web search for missing logos (Streamlit, Gatsby, etc.) → Custom() nodes
- **Verified Import Map**: SYSTEM_PROMPT uses only valid class names from installed `diagrams` library
- **Token Limit Handling**: auto-truncates large codebase summaries to fit model context windows
- **Human Review Pattern**: scoring/confidence workflows with feedback loops
- **LLM Provider Support**: AWS Bedrock, Azure OpenAI, generic OpenAI

## 📖 Usage

### Input Sources

```bash
# From an inline description:
python scripts/generate.py --description "A FastAPI backend with PostgreSQL and Redis" --name my_app

# From a description file:
python scripts/generate.py --file description.txt --name my_app --run

# From a local codebase path:
python scripts/generate.py --path /path/to/your/project --name my_app --run

# From a GitHub repository:
python scripts/generate.py --github https://github.com/owner/repo --name my_app --run
python scripts/generate.py --github https://github.com/patchy631/ai-engineering-hub/blob/main/Website-to-API-with-FireCrawl/app.py --name firecrawl_app --run


# From a GitHub repository subfolder:
python scripts/generate.py --github https://github.com/owner/repo/tree/main/subfolder --name my_app --run
```

### Diagram Types

#### Architecture Diagram (default)
Generates a layered architecture diagram as PNG, DOT, and Draw.io files in `output/`.

```bash
python scripts/generate.py --file description.txt --name my_app --type architecture --run
```

Output files:
- `output/my_app.png` — rendered architecture diagram
- `output/my_app.dot` — GraphViz source
- `output/my_app.drawio` — editable Draw.io file

#### Sequence Diagram (Mermaid)
Generates a Mermaid sequence diagram saved as a `.md` file. Renders natively in GitHub READMEs and VSCode (with the "Markdown Preview Mermaid Support" extension).

```bash
python scripts/generate.py --file description.txt --name my_app --type sequence
```

Output file:
- `output/my_app_sequence.md` — Mermaid sequence diagram

To preview in VSCode: open the file and press `Cmd+Shift+V`.

### Model Selection

```bash
# Default: gpt-4o-mini (fast, cheap — recommended for most use cases)
python scripts/generate.py --file description.txt --name my_app --run

# Use gpt-4o for complex or large repositories
python scripts/generate.py --github https://github.com/owner/repo --name my_app --model gpt-4o --run
```

### Self-Healing Script Generation

If the generated diagram script fails to run, the toolkit automatically:
1. Sends the error + script back to the LLM for fixing
2. Retries up to 3 times
3. Returns a user-friendly error message if all retries fail

No manual intervention needed — the system fixes common import errors, missing dependencies, and syntax issues automatically.

### Auto-Download Framework Logos

When the LLM references frameworks not in the `diagrams` library (e.g., Streamlit, Gatsby, Express), the toolkit:
1. Searches the web for the official logo
2. Downloads and saves it to `assets/`
3. Uses it as a `Custom()` node in the diagram

This ensures diagrams always have accurate, branded icons without manual logo management.

### All Options

```
usage: generate.py [-h] (--description | --file | --path | --github) --name NAME
                   [--type {architecture,sequence}] [--model MODEL]
                   [--run] [--script-output] [--api-key]

  --description, -d   Inline description of the architecture
  --file, -f          Path to a .txt description file
  --path, -p          Path to a local project directory
  --github, -g        GitHub repository URL
  --name, -n          Output diagram name (used as filename)
  --type, -t          Diagram type: architecture (default) or sequence
  --model, -m         OpenAI model (default: gpt-4o-mini)
  --run, -r           Auto-run the generated script after saving
  --api-key           OpenAI API key (overrides OPENAI_API_KEY env var)
```

Generated files appear in `output/`.
