from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import Users
from diagrams.aws.compute import Lambda
from diagrams.aws.ml import Bedrock
from diagrams.aws.storage import S3
from diagrams.aws.database import Dynamodb
from diagrams.aws.network import APIGateway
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

with Diagram("bedrock_agent", filename="output/bedrock_agent", outformat=["png", "dot"], show=False, graph_attr=graph_attr):
    with Cluster("Client Layer", graph_attr={"bgcolor": "#F5F5F5"}):
        client_gateway = Server("Client Gateway")
        users = Users("End Users")
        client_gateway >> users

    with Cluster("Edge Layer", graph_attr={"bgcolor": "#E3F2FD"}):
        edge_gateway = Server("Edge Gateway")
        api_gateway = APIGateway("API Gateway")
        edge_gateway >> api_gateway

    with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        app_gateway = Server("Application Gateway")
        lambda_function = Lambda("Lambda Action Group")
        app_gateway >> lambda_function

    with Cluster("AI/ML Layer", graph_attr={"bgcolor": "#EDE7F6"}):
        ai_gateway = Server("AI Gateway")
        bedrock_agent = Bedrock("Bedrock Agent")
        foundation_model = Bedrock("Claude 3 Haiku")
        embedding_model = Bedrock("Titan Embeddings")
        ai_gateway >> bedrock_agent
        bedrock_agent >> foundation_model
        bedrock_agent >> embedding_model

    with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = Server("Data Gateway")
        s3_bucket = S3("S3 Knowledge Base")
        opensearch = Dynamodb("OpenSearch Serverless")
        data_gateway >> s3_bucket
        data_gateway >> opensearch

    client_gateway >> Edge(label="HTTP") >> edge_gateway
    edge_gateway >> Edge(label="Invoke") >> app_gateway
    app_gateway >> Edge(label="Query") >> ai_gateway
    ai_gateway >> Edge(label="RAG") >> data_gateway

import subprocess, sys
from pathlib import Path
dot_file = "output/bedrock_agent.dot"
drawio_file = "output/bedrock_agent.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")