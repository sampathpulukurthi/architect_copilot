from diagrams import Diagram, Cluster, Edge
from diagrams.generic.compute import Rack
from diagrams.generic.storage import Storage
from diagrams.saas.analytics import Snowflake
from diagrams.saas.logging import Datadog
from diagrams.programming.language import Python
from diagrams.generic.network import Firewall

# Ensure output directory exists
from pathlib import Path
Path("output").mkdir(exist_ok=True)

graph_attr = {
    "splines": "ortho",
    "nodesep": "0.8",
    "ranksep": "1.2",
    "fontsize": "14",
    "bgcolor": "white",
    "pad": "0.5",
    "compound": "true",
}

with Diagram("sdlc_app", filename="output/sdlc_app", outformat=["png", "dot"], show=False, graph_attr=graph_attr):

    with Cluster("Data Ingestion & Unification Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = Rack("Data Gateway")
        elt_pipelines = Storage("ELT Pipelines (Fivetran/Airbyte)")
        cloud_data_warehouse = Snowflake("Cloud Data Warehouse")
        dbt = Storage("DBT (Data Build Tool)")

        data_gateway >> Edge(label="Ingest GL Data") >> elt_pipelines
        elt_pipelines >> Edge(label="Load Data") >> cloud_data_warehouse
        cloud_data_warehouse >> Edge(label="Transform & Map") >> dbt

    with Cluster("Agentic AI Framework Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        ai_gateway = Rack("AI Gateway")
        langchain = Storage("LangChain/AutoGPT")
        sql_tool = Storage("SQL Tool")
        code_interpreter = Python("Python Sandbox")
        vector_store = Storage("Vector Store (RAG)")
        guardrails = Firewall("NeMo Guardrails")

        ai_gateway >> Edge(label="Manage Reasoning") >> langchain
        ai_gateway >> Edge(label="Read-Only SQL Access") >> sql_tool
        ai_gateway >> Edge(label="Run Simulations") >> code_interpreter
        ai_gateway >> Edge(label="Access Unstructured Data") >> vector_store
        ai_gateway >> Edge(label="Enforce Guardrails") >> guardrails

    # Inter-layer connections
    data_gateway >> Edge(label="Semantic Layer Access") >> ai_gateway

import subprocess, sys
from pathlib import Path
dot_file = "output/sdlc_app.dot"
drawio_file = "output/sdlc_app.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")