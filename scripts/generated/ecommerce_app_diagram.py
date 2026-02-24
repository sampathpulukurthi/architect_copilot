from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import Users
from diagrams.onprem.network import Nginx
from diagrams.programming.framework import React, Fastapi
from diagrams.onprem.database import PostgreSQL, MongoDB
from diagrams.onprem.inmemory import Redis
from diagrams.onprem.queue import Kafka
from diagrams.saas.identity import Auth0
from diagrams.generic.storage import Storage
from diagrams.onprem.compute import Server
from diagrams.saas.logging import Datadog
from diagrams.onprem.network import Haproxy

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

with Diagram("ecommerce_app", filename="output/ecommerce_app", outformat=["png", "dot"], show=False, graph_attr=graph_attr):

    with Cluster("Client Layer", graph_attr={"bgcolor": "#F5F5F5"}):
        client_gateway = Server("Client Gateway")
        users = Users("End Users")
        react_app = React("React SPA")
        client_gateway >> users
        client_gateway >> react_app

    with Cluster("Edge Layer", graph_attr={"bgcolor": "#E3F2FD"}):
        edge_gateway = Server("Edge Gateway")
        nginx = Nginx("Nginx")
        edge_gateway >> nginx

    with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
        app_gateway = Server("Application Gateway")
        haproxy = Haproxy("Load Balancer")
        fastapi1 = Fastapi("FastAPI Instance 1")
        fastapi2 = Fastapi("FastAPI Instance 2")
        app_gateway >> haproxy
        haproxy >> fastapi1
        haproxy >> fastapi2

    with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
        data_gateway = Server("Data Gateway")
        postgres = PostgreSQL("PostgreSQL")
        redis = Redis("Redis")
        mongo = MongoDB("MongoDB")
        data_gateway >> postgres
        data_gateway >> redis
        data_gateway >> mongo

    with Cluster("Messaging Layer", graph_attr={"bgcolor": "#F3E5F5"}):
        messaging_gateway = Server("Messaging Gateway")
        kafka = Kafka("Kafka")
        messaging_gateway >> kafka

    with Cluster("External Services", graph_attr={"bgcolor": "#FCE4EC"}):
        external_gateway = Server("External Gateway")
        auth0 = Auth0("Auth0")
        stripe = Storage("Stripe")
        sendgrid = Server("SendGrid")
        s3 = Storage("AWS S3")
        external_gateway >> auth0
        external_gateway >> stripe
        external_gateway >> sendgrid
        external_gateway >> s3

    with Cluster("Observability", graph_attr={"bgcolor": "#E0F7FA"}):
        observability_gateway = Server("Observability Gateway")
        datadog = Datadog("Datadog")
        observability_gateway >> datadog

    # Inter-layer connections
    client_gateway >> Edge(label="HTTPS") >> edge_gateway
    edge_gateway >> Edge(label="HTTP") >> app_gateway
    app_gateway >> Edge(label="SQL") >> data_gateway
    app_gateway >> Edge(label="Cache") >> data_gateway
    app_gateway >> Edge(label="NoSQL") >> data_gateway
    app_gateway >> Edge(label="Events") >> messaging_gateway
    app_gateway >> Edge(label="Auth") >> external_gateway
    app_gateway >> Edge(label="Payments") >> external_gateway
    app_gateway >> Edge(label="Emails") >> external_gateway
    app_gateway >> Edge(label="Images") >> external_gateway
    app_gateway >> Edge(label="Monitoring") >> observability_gateway

import subprocess, sys
from pathlib import Path
dot_file = "output/ecommerce_app.dot"
drawio_file = "output/ecommerce_app.drawio"
result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
if result.returncode == 0:
    print(f"✓ Draw.io file generated: {drawio_file}")
else:
    print(f"Warning: Draw.io conversion failed: {result.stderr}")
print("\nGenerated files:")
print(f"  - {dot_file.replace('.dot', '.png')}")
print(f"  - {dot_file}")
print(f"  - {drawio_file}")