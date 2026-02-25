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

- **Azure Infrastructure Diagrams** from Terraform, Bicep, ARM templates
- **Azure Export Import** from live Azure environment JSON exports
- **Application Architecture Diagrams** from codebase analysis
- **Multi-format Output**: PNG, GraphViz DOT, and editable Draw.io
- **Reusable Config**: Centralized styles, colors, and icon mappings

## 📖 Usage

```bash
# From an inline description:
python scripts/generate.py --description "A FastAPI backend with PostgreSQL and Redis" --name my_app

# From a description file:
python scripts/generate.py --file templates/azure_three_tier.txt --name azure_app --run

# From a codebase path:
python scripts/generate.py --path /path/to/your/project --name my_app --run

# From a GitHub repository:
python scripts/generate.py --github https://github.com/owner/repo --name my_app --run


python scripts/generate.py --github https://github.com/aws-samples/francis-genai-rag-chatbot --name rag_chatbot_app --run



python scripts/generate.py --file description.txt --name address_parser --run


```

Generated files appear in `output/` as PNG, DOT, and Draw.io formats.
