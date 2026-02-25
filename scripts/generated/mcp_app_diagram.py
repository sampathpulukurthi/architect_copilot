from diagrams import Diagram, Cluster, Edge
from diagrams.azure.compute import VM
from diagrams.azure.network import Firewall
from diagrams.programming.framework import Fastapi, React
from diagrams.custom import Custom
from diagrams.onprem.inmemory import Redis
from diagrams.onprem.client import Users
from diagrams.generic.network import Router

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

with Diagram("mcp_app", filename="output/mcp_app", outformat=["png", "dot"], show=False, graph_attr=graph_attr):
    with Cluster("Client Layer", graph_attr={"bgcolor": "#F5F5F5"}):
        client_gateway = Router("Client Gateway")
        users = Users("End Users")
        react_app = React("Next.js App")
        client_gateway >> users
        client_gateway >> react_app

    with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        app_gateway = VM("Application Gateway")
        fastapi_service = Fastapi("FastAPI Service")
        llm_parser = VM("LLM Parser")
        app_gateway >> fastapi_service
        app_gateway >> llm_parser

    with Cluster("AI/ML Layer", graph_attr={"bgcolor": "#EDE7F6"}):
        ai_gateway = VM("AI Gateway")
        openai_llm = Custom("LLM", "/Users/sampathpulukurthi/aiprojects/architect_copilot/arch-viz-toolkit/assets/LLM.png")
        ai_gateway >> openai_llm

    with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = VM("Data Gateway")
        redis_cache = Redis("Redis Cache")
        data_gateway >> redis_cache

    client_gateway >> Edge(label="HTTP") >> app_gateway
    app_gateway >> Edge(label="LLM API") >> ai_gateway
    app_gateway >> Edge(label="Cache Access") >> data_gateway

import subprocess, sys
from pathlib import Path
dot_file = "output/mcp_app.dot"
drawio_file = "output/mcp_app.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")