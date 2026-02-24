from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import Users
from diagrams.onprem.compute import Server
from diagrams.onprem.database import PostgreSQL
from diagrams.programming.framework import Django, React
from diagrams.custom import Custom
from diagrams.generic.storage import Storage

# Ensure output directory exists
from pathlib import Path
Path("output").mkdir(exist_ok=True)

with Diagram("Address Parser Accelerator", filename="output/address_parser_v2", outformat=["png", "dot"], show=False):
    graph_attr = {
        "splines": "ortho",
        "nodesep": "0.8",
        "ranksep": "1.2",
        "fontsize": "14",
        "bgcolor": "white",
        "pad": "0.5",
        "compound": "true",
    }

    with Cluster("Client Layer", graph_attr={"bgcolor": "#F5F5F5"}):
        client_gateway = Server("Client Gateway")
        user = Users("User")
        frontend = React("Frontend Dashboard")
        client_gateway >> user
        client_gateway >> frontend

    with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        app_gateway = Server("Application Gateway")
        django_api = Django("Django API")
        rule_based_parser = Server("Rule-Based Parser")
        llm_parser = Server("LLM Parser")
        scoring_module = Server("Scoring Module")
        validation_module = Server("Validation & Enrichment")
        app_gateway >> django_api
        django_api >> rule_based_parser
        django_api >> llm_parser
        django_api >> scoring_module
        django_api >> validation_module

    with Cluster("AI/ML Layer", graph_attr={"bgcolor": "#EDE7F6"}):
        ai_gateway = Server("AI Gateway")
        llm = Custom("LLM", "/Users/sampathpulukurthi/aiprojects/architect_copilot/arch-viz-toolkit/assets/LLM.png")
        ai_gateway >> llm_parser
        llm_parser >> Edge(label="LLM API") >> llm

    with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = Server("Data Gateway")
        database = PostgreSQL("Database")
        data_gateway >> database

    with Cluster("External Services", graph_attr={"bgcolor": "#FCE4EC"}):
        external_gateway = Server("External Gateway")
        geocoding_service = Storage("Geocoding Service")
        external_gateway >> geocoding_service

    with Cluster("Observability", graph_attr={"bgcolor": "#E0F7FA"}):
        observability_gateway = Server("Observability Gateway")
        logging_service = Storage("Logging Service")
        observability_gateway >> logging_service

    # Inter-layer connections
    client_gateway >> Edge(label="HTTP") >> app_gateway
    app_gateway >> Edge(label="SQL") >> data_gateway
    app_gateway >> Edge(label="Geocode") >> external_gateway
    app_gateway >> Edge(label="Logs") >> observability_gateway

import subprocess, sys
from pathlib import Path
dot_file = "output/address_parser_v2.dot"
drawio_file = "output/address_parser_v2.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")