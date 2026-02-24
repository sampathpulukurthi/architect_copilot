from diagrams import Diagram, Cluster, Edge
from diagrams.programming.framework import Fastapi, React
from diagrams.programming.language import Python, JavaScript
from diagrams.onprem.client import Users
from diagrams.onprem.network import Internet
from diagrams.generic.storage import Storage
from diagrams.generic.compute import Rack
from diagrams.onprem.compute import Server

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

with Diagram("url_copilot", graph_attr=graph_attr, outformat=["png", "dot"], show=False, filename="output/url_copilot"):
    
    users = Users("Users")
    
    with Cluster("Frontend", graph_attr={"bgcolor": "#E3F2FD"}):
        react_app = React("React App")
        users >> Edge(label="HTTP") >> react_app

    with Cluster("Backend", graph_attr={"bgcolor": "#E8F5E9"}):
        fastapi_app = Fastapi("FastAPI")
        langchain_server = Server("LangChain")
        openai_api = Internet("OpenAI API")
        
        react_app >> Edge(label="HTTP") >> fastapi_app
        fastapi_app >> Edge(label="LLM Requests") >> langchain_server
        langchain_server >> Edge(label="API Calls") >> openai_api

    with Cluster("Storage", graph_attr={"bgcolor": "#FFF3E0"}):
        vector_db = Storage("Vector Database")
        fastapi_app >> Edge(label="Store Embeddings") >> vector_db

    with Cluster("External APIs", graph_attr={"bgcolor": "#F3E5F5"}):
        web_content = Internet("Web Content")
        extractor_service = Server("Extractor Service")
        
        fastapi_app >> Edge(label="Extract URL") >> extractor_service
        extractor_service >> Edge(label="Fetch & Extract") >> web_content

import subprocess, sys
from pathlib import Path
dot_file = "output/url_copilot.dot"
drawio_file = "output/url_copilot.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")