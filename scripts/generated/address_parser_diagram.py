from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import Users
from diagrams.programming.framework import Django, React
from diagrams.programming.language import Python
from diagrams.onprem.database import PostgreSQL
from diagrams.custom import Custom
from diagrams.generic.storage import Storage
from diagrams.onprem.compute import Server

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

with Diagram("Address Parser", filename="output/address_parser", outformat=["png", "dot"], show=False, graph_attr=graph_attr):

    with Cluster("Client Layer", graph_attr={"bgcolor": "#F5F5F5"}):
        client_gateway = Server("Client Gateway")
        user = Users("User")
        frontend = React("Frontend Dashboard")
        user >> frontend >> client_gateway

    with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        app_gateway = Server("Application Gateway")
        django_api = Django("Django REST API")
        rule_based_parser = Server("Rule-Based Parser")
        llm_parser = Server("LLM Parser")
        scoring_module = Server("Scoring Module")
        human_reviewer = Users("Human Reviewer")

        app_gateway >> django_api
        django_api >> Edge(label="Rule-Based") >> rule_based_parser
        django_api >> Edge(label="LLM-Based") >> llm_parser
        rule_based_parser >> Edge(label="Score") >> scoring_module
        llm_parser >> Edge(label="Score") >> scoring_module
        scoring_module >> Edge(label="Low Confidence") >> human_reviewer
        django_api << Edge(label="Feedback", color="darkorange", style="dashed") << human_reviewer

    with Cluster("AI/ML Layer", graph_attr={"bgcolor": "#EDE7F6"}):
        ai_gateway = Server("AI/ML Gateway")
        llm = Custom("LLM", "/Users/sampathpulukurthi/aiprojects/architect_copilot/arch-viz-toolkit/assets/LLM.png")
        ai_gateway >> llm

    with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = Server("Data Gateway")
        database = PostgreSQL("Database")
        data_gateway >> database

    with Cluster("External Services", graph_attr={"bgcolor": "#FCE4EC"}):
        external_gateway = Server("External Gateway")
        geocoding_service = Storage("Geocoding Service")
        external_gateway >> geocoding_service

    # Inter-layer connections
    client_gateway >> Edge(label="HTTP") >> app_gateway
    app_gateway >> Edge(label="LLM API") >> ai_gateway
    app_gateway >> Edge(label="SQL") >> data_gateway
    app_gateway >> Edge(label="Geocode") >> external_gateway

# DOT to Draw.io conversion
import subprocess, sys
dot_file = "output/address_parser.dot"
drawio_file = "output/address_parser.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")