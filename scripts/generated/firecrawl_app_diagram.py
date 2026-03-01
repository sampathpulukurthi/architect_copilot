from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import Users, Client
from diagrams.onprem.compute import Server, Nomad
from diagrams.onprem.database import PostgreSQL, MongoDB
from diagrams.onprem.inmemory import Redis
from diagrams.onprem.queue import Kafka
from diagrams.onprem.network import Internet, Haproxy
from diagrams.onprem.storage import Glusterfs
from diagrams.programming.framework import NextJs
from diagrams.programming.language import Python
from diagrams.custom import Custom

with Diagram("firecrawl_app", filename="output/firecrawl_app", outformat=["png", "dot"], show=False):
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
        users = Users("Users")
        nextjs = NextJs("Next.js Frontend")
        
        client_gateway >> users
        client_gateway >> nextjs

    with Cluster("Edge Layer", graph_attr={"bgcolor": "#E3F2FD"}):
        edge_gateway = Server("Edge Gateway")
        haproxy = Haproxy("Load Balancer")
        
        edge_gateway >> haproxy

    with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        app_gateway = Server("Application Gateway")
        streamlit_app = Server("Streamlit App")
        firecrawl_api = Server("Firecrawl API")
        
        app_gateway >> streamlit_app
        app_gateway >> firecrawl_api

    with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = Server("Data Gateway")
        mongodb = MongoDB("MongoDB")
        
        data_gateway >> mongodb

    with Cluster("External Services", graph_attr={"bgcolor": "#FCE4EC"}):
        external_gateway = Server("External Services Gateway")
        openai_api = Server("OpenAI API")
        
        external_gateway >> openai_api

    # Connections between layers
    client_gateway >> Edge(label="HTTP") >> edge_gateway
    edge_gateway >> Edge(label="API Calls") >> app_gateway
    app_gateway >> Edge(label="Data") >> data_gateway
    app_gateway >> Edge(label="Web Scraping") >> external_gateway

import subprocess, sys
from pathlib import Path
dot_file = "output/firecrawl_app.dot"
drawio_file = "output/firecrawl_app.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")