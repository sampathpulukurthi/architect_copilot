from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import Users
from diagrams.aws.compute import Lambda
from diagrams.aws.network import APIGateway, CloudFront
from diagrams.aws.database import RDS, Dynamodb
from diagrams.aws.ml import Bedrock
from diagrams.aws.storage import S3
from diagrams.programming.framework import React
from diagrams.generic.network import Firewall
from diagrams.generic.storage import Storage
from diagrams.custom import Custom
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

with Diagram("rag_chatbot_app", filename="output/rag_chatbot_app", outformat=["png", "dot"], show=False, graph_attr=graph_attr):
    with Cluster("Client Layer", graph_attr={"bgcolor": "#F5F5F5"}):
        client_gateway = Users("Client Gateway")
        react_app = React("React App")
        client_gateway >> Edge(label="WebSocket") >> react_app

    with Cluster("Edge Layer", graph_attr={"bgcolor": "#E3F2FD"}):
        edge_gateway = APIGateway("API Gateway")
        cloudfront = CloudFront("CloudFront")
        firewall = Firewall("AWS WAF")
        edge_gateway >> cloudfront
        cloudfront >> firewall

    with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        app_gateway = Lambda("App Gateway")
        chat_lambda = Lambda("Chat Lambda")
        inference_lambda = Lambda("Inference Lambda")
        app_gateway >> chat_lambda
        app_gateway >> inference_lambda

    with Cluster("AI/ML Layer", graph_attr={"bgcolor": "#EDE7F6"}):
        ai_gateway = Bedrock("Bedrock Agent")
        foundation_model = Bedrock("Foundation Model")
        embedding_model = Bedrock("Embedding Model")
        ai_gateway >> foundation_model
        ai_gateway >> embedding_model

    with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = Storage("Data Gateway")
        postgres = RDS("Aurora PostgreSQL")
        dynamodb = Dynamodb("DynamoDB")
        s3 = S3("S3")
        data_gateway >> postgres
        data_gateway >> dynamodb
        data_gateway >> s3

    with Cluster("External Services", graph_attr={"bgcolor": "#FCE4EC"}):
        external_gateway = Storage("External Gateway")
        cognito = Storage("Amazon Cognito")
        external_gateway >> cognito

    client_gateway >> Edge(label="HTTP") >> edge_gateway
    edge_gateway >> Edge(label="API Calls") >> app_gateway
    app_gateway >> Edge(label="LLM API") >> ai_gateway
    app_gateway >> Edge(label="SQL") >> data_gateway
    app_gateway >> Edge(label="Auth") >> external_gateway

import subprocess, sys
from pathlib import Path
dot_file = "output/rag_chatbot_app.dot"
drawio_file = "output/rag_chatbot_app.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")