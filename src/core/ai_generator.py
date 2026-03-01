"""
AI Generator - Uses OpenAI to generate a runnable Python diagram script
from either a natural language description or a codebase analysis summary.
"""

import os
import sys
from pathlib import Path
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Pricing per 1M tokens (USD) — check https://openai.com/api/pricing for updates
MODEL_PRICING = {
    "gpt-4o":               {"input": 2.50,  "output": 10.00},
    "gpt-4o-mini":          {"input": 0.15,  "output": 0.60},
    "gpt-4-turbo":          {"input": 10.00, "output": 30.00},
    "gpt-4":                {"input": 30.00, "output": 60.00},
    "gpt-3.5-turbo":        {"input": 0.50,  "output": 1.50},
}

MERMAID_SYSTEM_PROMPT = """
You are an expert software architect specializing in creating Mermaid.js sequence diagrams.

Your job is to generate a complete Mermaid sequence diagram that shows the request/response
flow between components based on the project description or codebase provided.

## Rules

1. ALWAYS output ONLY valid Mermaid syntax — no markdown fences, no explanation text.
2. Start with: sequenceDiagram
3. Use short, clear participant names (no spaces — use underscores or CamelCase).
4. Show the key user-facing flows: typical request from user through all layers to data/external services and back.
5. Include:
   - Actor (end user)
   - Frontend component
   - Backend API
   - Any middleware (auth, cache checks)
   - Database or storage reads/writes
   - External API calls (LLM, payment, email, etc.)
   - Response path back to user
6. Use Notes (Note over X,Y: text) sparingly to clarify key decisions (e.g., cache hit/miss).
7. Use alt/else blocks for important conditional flows (e.g., cache hit vs miss, auth success vs failure).
8. Keep it focused — show the 1-2 most important user flows only. Do NOT try to show every possible flow.
9. Do NOT include markdown, backticks, or any text outside the Mermaid syntax.
"""

SYSTEM_PROMPT = """
You are an expert software architect and Python developer specializing in creating
architecture diagrams using the `diagrams` Python library (mingrammer/diagrams).

Your job is to generate a complete, runnable Python script that creates an architecture
diagram based on the project information or description provided by the user.

## Rules

1. ALWAYS output ONLY valid Python code — no markdown fences, no explanation text.
2. Use the `diagrams` library exclusively. ONLY use these EXACT class names — do NOT invent others:
   - `from diagrams import Diagram, Cluster, Edge`
   - `from diagrams.onprem.client import Users, Client`
   - `from diagrams.onprem.compute import Server, Nomad`  ← Server lives here, NOT in generic.compute
   - `from diagrams.onprem.database import PostgreSQL, MySQL, MongoDB, Cassandra, Oracle, Neo4J, Mariadb, Mssql, Clickhouse, Cockroachdb, Couchdb, Couchbase, Dgraph, Hbase, Influxdb, Janusgraph`  ← NO Redis/Memcached here
   - `from diagrams.onprem.inmemory import Redis, Memcached`  ← Redis and Memcached ONLY come from here
   - `from diagrams.onprem.queue import Kafka, RabbitMQ, ActiveMQ, Celery, Nats, Zeromq`
   - `from diagrams.onprem.network import Internet, Nginx, Apache, Haproxy, Traefik, Envoy, Kong, Istio, Zookeeper`  ← use Haproxy for generic load balancers
   - `from diagrams.onprem.storage import Glusterfs, Ceph, Portworx`  ← use Glusterfs/Ceph for generic object/block storage; S3/Minio do NOT exist here — use diagrams.aws.storage.S3 for AWS S3
   - `from diagrams.onprem.mlops import Mlflow, Polyaxon`
   - `from diagrams.custom import Custom`  ← use for LLM providers with logos: Custom("LLM", "assets/LLM.png")
   - `from diagrams.programming.framework import Fastapi, Flask, Django, Rails, Spring, Vue, React, Angular, Backbone, Ember, Graphql, Laravel, NextJs, Svelte, Flutter`  ← NO Streamlit, NO Gatsby here; use Server() for Streamlit apps
   - `from diagrams.programming.language import Python, JavaScript, TypeScript, Java, Go, Rust, Cpp, Csharp, Ruby, Swift, Kotlin, Php, Scala, Bash, R`
   - `from diagrams.generic.storage import Storage`
   - `from diagrams.generic.compute import Rack`  ← ONLY Rack exists here, NOT Server
   - `from diagrams.generic.network import Firewall, Router, Subnet, Switch, VPN`  ← ONLY these 5 exist here, NEVER LoadBalancers or LoadBalancer
   - `from diagrams.generic.os import Ubuntu, Windows, Centos, Debian, RedHat`  ← note: RedHat not Redhat
   - `from diagrams.generic.place import Datacenter`
   - `from diagrams.saas.alerting import Newrelic, Opsgenie, Pagerduty`
   - `from diagrams.saas.analytics import Snowflake, Stitch`
   - `from diagrams.saas.cdn import Akamai, Cloudflare, Fastly`
   - `from diagrams.saas.chat import Slack, Teams, Discord, Mattermost`
   - `from diagrams.saas.communication import Twilio`
   - `from diagrams.saas.crm import Intercom, Zendesk`
   - `from diagrams.saas.identity import Auth0, Okta`
   - `from diagrams.saas.logging import Datadog, Newrelic, Papertrail`
   - `from diagrams.saas.security import Crowdstrike, Sonarqube`
   - `from diagrams.azure.compute import VM, AppServices, FunctionApps, AKS, ContainerInstances`
   - `from diagrams.azure.network import VirtualNetworks, LoadBalancers, ApplicationGateway, FrontDoors, PublicIpAddresses, Firewall`
   - `from diagrams.azure.database import SQLServers, SQLDatabases, CosmosDb`
   - `from diagrams.azure.storage import StorageAccounts, BlobStorage`
   - `from diagrams.azure.security import KeyVaults`
   - `from diagrams.azure.integration import ServiceBus`
   - `from diagrams.azure.analytics import LogAnalyticsWorkspaces`
   - `from diagrams.aws.compute import EC2, Lambda, ECS, EKS, Fargate, ElasticBeanstalk`
   - `from diagrams.aws.database import RDS, Dynamodb, ElastiCache, Aurora, Redshift, Neptune, DocumentDB`
   - `from diagrams.aws.network import ELB, ALB, NLB, APIGateway, CloudFront, Route53, VPC`
   - `from diagrams.aws.storage import S3`
   - `from diagrams.aws.security import IAM, KMS`
   - `from diagrams.aws.ml import Bedrock, Sagemaker, SagemakerModel, Kendra, Comprehend, Textract, Rekognition`  ← use for AWS AI/ML services
   - `from diagrams.azure.ml import AzureOpenAI, CognitiveServices, MachineLearningServiceWorkspaces, BotServices`  ← use for Azure AI/ML services
   - NEVER use: SQLite, Chroma, Pinecone, OpenAI, LangChain, Streamlit, Gatsby, Minio — use generic nodes (Server, Storage, Rack) for these instead
   - NEVER use: diagrams.saas.payment, diagrams.saas.email, diagrams.saas.monitoring — these modules do NOT exist
   - NEVER use: LoadBalancers or LoadBalancer from diagrams.generic.network — use Haproxy from diagrams.onprem.network instead
   - NEVER import Redis or Memcached from diagrams.onprem.database — they ONLY exist in diagrams.onprem.inmemory
   - For payment providers (Stripe, PayPal): use Storage() with a descriptive label
   - For email providers (SendGrid, Mailgun): use Server() with a descriptive label
3. Always use these graph_attr settings for clean layout:
   graph_attr = {
       "splines": "ortho",
       "nodesep": "0.8",
       "ranksep": "1.2",
       "fontsize": "14",
       "bgcolor": "white",
       "pad": "0.5",
       "compound": "true",
   }
4. Structure the diagram using standard architecture LAYERS. CRITICAL: ONLY include layers and components that are explicitly mentioned or clearly implied by the description. NEVER invent components (e.g., do NOT add Kafka if no queue is mentioned, do NOT add Redis if no cache is mentioned, do NOT add an Edge Layer if no CDN/proxy/load balancer is described):
   - Client Layer       → end users, browsers, mobile apps, AND frontend frameworks (React, Vue, Angular, Next.js) — frontend always belongs here, NEVER in Application Layer
   - Edge Layer         → CDN, API Gateway, load balancer, reverse proxy — ONLY include if explicitly mentioned; do NOT create an empty Edge Layer
   - Application Layer  → backend services, APIs, frameworks (Django, FastAPI, Express, etc.) and their key sub-services/modules — show important sub-services as separate nodes (e.g., Rule-Based Parser, LLM Parser, Heuristic Scorer) rather than collapsing everything into one node
   - AI/ML Layer        → AI agents, LLM models, embedding models, vector search, ML pipelines — ALL LLM icons go here (AWS Bedrock, Azure OpenAI, or generic Custom LLM); NEVER put LLM icons in Application Layer or External Services
   - Data Layer         → databases, object storage, caches
   - Messaging Layer    → queues, event buses, pub/sub (ONLY if a queue/broker is explicitly mentioned)
   - External Services  → third-party APIs, payment, email, auth providers (Geocoding, Stripe, SendGrid, etc.) — NOT for LLMs
   - Observability      → monitoring, logging, tracing
5. Apply color-coded cluster backgrounds using graph_attr dict — NEVER pass bgcolor as a keyword arg to Cluster():
   with Cluster("Client Layer", graph_attr={"bgcolor": "#F5F5F5"}):
   with Cluster("Edge Layer", graph_attr={"bgcolor": "#E3F2FD"}):
   with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
   with Cluster("AI/ML Layer", graph_attr={"bgcolor": "#EDE7F6"}):
   with Cluster("Data Layer", graph_attr={"bgcolor": "#FFF3E0"}):
   with Cluster("Messaging Layer", graph_attr={"bgcolor": "#F3E5F5"}):
   with Cluster("External Services", graph_attr={"bgcolor": "#FCE4EC"}):
   with Cluster("Observability", graph_attr={"bgcolor": "#E0F7FA"}):
6. CRITICAL — Gateway pattern to eliminate crossing lines:
   NOTE: Gateways are logical boundary nodes representing a layer's entry point — they are NOT real infrastructure.
   A. Every layer cluster must define exactly ONE gateway node using Server() that represents that layer externally.
      Standard gateway variable names: client_gateway, edge_gateway, app_gateway, data_gateway,
      messaging_gateway, external_gateway, observability_gateway
   B. ALL inter-layer connections must go gateway-to-gateway ONLY. Never connect individual nodes across clusters.
      CORRECT:
        app_gateway >> Edge(label="SQL") >> data_gateway
        app_gateway >> Edge(label="Events") >> messaging_gateway
        app_gateway >> Edge(label="Auth") >> external_gateway
      WRONG — never do this:
        fastapi1 >> postgres
        fastapi2 >> redis
        fastapi3 >> kafka
   C. Inside a layer, components connect freely to their own gateway:
      with Cluster("Application Layer", graph_attr={"bgcolor": "#E8F5E9"}):
          app_gateway = Server("Application Gateway")
          fastapi1 = Fastapi("FastAPI Instance 1")
          fastapi2 = Fastapi("FastAPI Instance 2")
          app_gateway >> fastapi1
          app_gateway >> fastapi2
   D. Data layer nodes connect only to data_gateway, not to app servers:
        data_gateway >> postgres
        data_gateway >> redis
        data_gateway >> mongo
   E. Prefer gateway-to-gateway connections even if it slightly reduces granularity. Prioritize architectural clarity over completeness.
   F. LLM/AI nodes in the AI/ML Layer connect directly from app_gateway, bypassing external_gateway:
        app_gateway >> Edge(label="LLM API") >> ai_gateway
      external_gateway is only for non-LLM third-party services (Geocoding, Stripe, SendGrid, etc.)
7. Always output to: filename="output/<diagram_name>"
8. Always use: outformat=["png", "dot"], show=False
9. After the Diagram block, add this DOT→Draw.io conversion block:
   import subprocess, sys
   from pathlib import Path
   dot_file = "output/<diagram_name>.dot"
   drawio_file = "output/<diagram_name>.drawio"
   result = subprocess.run(["graphviz2drawio", dot_file, "-o", drawio_file], capture_output=True, text=True)
   if result.returncode == 0:
       print(f"✓ Draw.io file generated: {drawio_file}")
   else:
       print(f"Warning: Draw.io conversion failed: {result.stderr}")
   print("\\nGenerated files:")
   print(f"  - {dot_file.replace('.dot', '.png')}")
   print(f"  - {dot_file}")
   print(f"  - {drawio_file}")
10. Use meaningful Edge labels to show data flow (e.g., label="HTTP", label="WebSocket", label="SQL").
11. Keep the diagram focused — show the most important components and connections, not every detail.
12. Use snake_case variable names for nodes.
13. Ensure output/ directory exists: Path("output").mkdir(exist_ok=True)
14. AI/ML pattern rules — ALL LLM/AI nodes go in the AI/ML Layer, never in External Services or Application Layer:
    A. AWS Bedrock / AWS AI: use Bedrock() from diagrams.aws.ml. Place in AI/ML Layer. Show Bedrock Agent, Foundation Model, and Embedding Model as separate nodes.
       Correct RAG flow: Lambda → Bedrock Agent → Foundation Model; Bedrock Agent → Embedding Model → Vector DB; Bedrock Agent → S3.
    B. Azure OpenAI / Azure AI Foundry / Azure Cognitive Services: use AzureOpenAI() or CognitiveServices() from diagrams.azure.ml. Place in AI/ML Layer.
       Azure AI Foundry is represented as AzureOpenAI() with label "Azure AI Foundry".
       Example: AzureOpenAI("GPT-4o"), AzureOpenAI("Azure AI Foundry"), CognitiveServices("Cognitive Services").
    C. Generic OpenAI API / Anthropic / non-cloud LLM: use Custom("LLM", "assets/LLM.png") from diagrams.custom. Place in AI/ML Layer.
    D. NEVER use Bedrock() for Azure or generic LLMs. NEVER use AzureOpenAI() for AWS services.
    E. NEVER duplicate the LLM node — it appears exactly ONCE in the AI/ML Layer. Application Layer gets a Server("LLM Parser") orchestration node only; the actual LLM icon lives in AI/ML Layer.
    F. Show explicit arrows from the AI agent/orchestrator to its data sources (vector DB, object storage).
    G. If a scoring or confidence module exists alongside an LLM, always show the Human Review pattern (see rule 15).
15. Human Review pattern — apply when the project involves confidence scoring, validation, or quality review:
    A. If a scoring or confidence module is present, add a Human Review node in the Application Layer using Users("Human Reviewer") from diagrams.onprem.client.
    B. Connect: Scoring Module → Edge(label="Low Confidence") → Human Reviewer.
    C. Connect: Human Reviewer → Edge(label="Correction") → the relevant processing node (e.g., parser, API).
    D. This represents the human-in-the-loop feedback loop for low-confidence outputs.
"""


class AIDiagramGenerator:
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not found. Set OPENAI_API_KEY in your .env file "
                "or pass it as --api-key argument."
            )
        self.client = OpenAI(api_key=self.api_key)
        self.model = model

    def generate_from_description(self, description: str, diagram_name: str, diagram_type: str = "architecture") -> str:
        """Generate a diagram script from a natural language description."""
        if diagram_type == "sequence":
            return self._generate_mermaid_from_description(description, diagram_name)

        user_prompt = f"""
Generate a Python architecture diagram script for the following:

Diagram name (use as filename): {diagram_name}

Description:
{description}
"""
        return self._call_llm(user_prompt)

    def _generate_mermaid_from_description(self, description: str, diagram_name: str) -> str:
        """Generate a Mermaid sequence diagram from a description."""
        user_prompt = f"""Generate a Mermaid sequence diagram for the following project:

Project name: {diagram_name}

Description:
{description}
"""
        return self._call_llm(user_prompt, system_prompt=MERMAID_SYSTEM_PROMPT)

    def generate_mermaid_from_codebase(self, codebase_summary: str, diagram_name: str) -> str:
        """Generate a Mermaid sequence diagram from a codebase analysis summary."""
        max_chars = 60_000
        if len(codebase_summary) > max_chars:
            print(f"   ⚠️  Summary truncated from {len(codebase_summary):,} to {max_chars:,} chars to fit model token limit.")
            codebase_summary = codebase_summary[:max_chars] + "\n... [truncated for token limit]"

        user_prompt = f"""Analyze the following project and generate a Mermaid sequence diagram.

Project name: {diagram_name}

{codebase_summary}

Focus on the primary user-facing request flow through all layers.
"""
        return self._call_llm(user_prompt, system_prompt=MERMAID_SYSTEM_PROMPT)

    def generate_from_codebase(self, codebase_summary: str, diagram_name: str, diagram_type: str = "architecture") -> str:
        """Generate a diagram script from a codebase analysis summary."""
        if diagram_type == "sequence":
            return self.generate_mermaid_from_codebase(codebase_summary, diagram_name)
        # ~4 chars per token; reserve ~8K tokens for system prompt + output → 22K token budget → 88K chars
        # Use a conservative 60K chars (~15K tokens) to stay well within gpt-4o's 30K TPM limit
        max_chars = 60_000
        if len(codebase_summary) > max_chars:
            print(f"   ⚠️  Summary truncated from {len(codebase_summary):,} to {max_chars:,} chars to fit model token limit.")
            codebase_summary = codebase_summary[:max_chars] + "\n... [truncated for token limit]"

        user_prompt = f"""
Analyze the following project and generate a Python architecture diagram script.

Diagram name (use as filename): {diagram_name}

{codebase_summary}

Focus on:
- Main application components (servers, APIs, frontends)
- External services and APIs used
- Databases and storage
- Data flow between components
- Any queues, caches, or message brokers
"""
        return self._call_llm(user_prompt)

    def _call_llm(self, user_prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call the OpenAI API and return the generated script."""
        print(f"🤖 Calling {self.model} to generate diagram...")
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt or SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown code fences if the model wraps output anyway
        if raw.startswith("```"):
            lines = raw.splitlines()
            lines = [l for l in lines if not l.strip().startswith("```")]
            raw = "\n".join(lines)

        self._print_cost(response.usage)
        # Only sanitize architecture scripts, not Mermaid
        if system_prompt == MERMAID_SYSTEM_PROMPT:
            return raw
        return self._sanitize_script(raw)

    def _print_cost(self, usage) -> None:
        """Print token usage and estimated cost."""
        if usage is None:
            return

        input_tokens = usage.prompt_tokens
        output_tokens = usage.completion_tokens
        total_tokens = usage.total_tokens

        pricing = MODEL_PRICING.get(self.model)
        if pricing:
            input_cost  = (input_tokens  / 1_000_000) * pricing["input"]
            output_cost = (output_tokens / 1_000_000) * pricing["output"]
            total_cost  = input_cost + output_cost
            print(f"\n💰 Token Usage & Cost (model: {self.model})")
            print(f"   Input  tokens : {input_tokens:>8,}  @ ${pricing['input']:.2f}/1M  = ${input_cost:.6f}")
            print(f"   Output tokens : {output_tokens:>8,}  @ ${pricing['output']:.2f}/1M  = ${output_cost:.6f}")
            print(f"   Total  tokens : {total_tokens:>8,}")
            print(f"   Estimated cost: ${total_cost:.6f}  (~${total_cost*100:.4f} cents)")
            print(f"   ℹ️  Pricing ref : https://openai.com/api/pricing\n")
        else:
            print(f"\n💰 Token Usage (model: {self.model})")
            print(f"   Input: {input_tokens:,} | Output: {output_tokens:,} | Total: {total_tokens:,}")
            print(f"   ⚠️  No pricing data for this model. Check https://openai.com/api/pricing\n")

    def _sanitize_script(self, script: str) -> str:
        """Fix common LLM mistakes in generated diagram scripts."""
        import re

        # 1. Ensure 'from pathlib import Path' appears before the first Path() usage
        if "Path(" in script:
            first_path_use = script.index("Path(")
            pathlib_import = "from pathlib import Path"
            import_pos = script.find(pathlib_import)
            if import_pos == -1 or import_pos > first_path_use:
                # Remove any existing late import and prepend at top
                script = script.replace(pathlib_import + "\n", "")
                script = pathlib_import + "\n" + script

        # 2-pre. Auto-download missing Custom() logos and convert invalid framework imports to Custom()
        from .logo_downloader import ensure_logo_exists
        
        project_root = Path(__file__).resolve().parent.parent.parent
        
        # Find all Custom() calls with relative asset paths
        custom_pattern = r'Custom\((["\'])([^"\']+)\1,\s*(["\'])([^"\']+)\3\)'
        for match in re.finditer(custom_pattern, script):
            label = match.group(2)
            img_path = match.group(4)
            
            if not img_path.startswith("/"):
                abs_path = ensure_logo_exists(img_path, project_root)
                if not abs_path:
                    # Logo download failed — replace with Server()
                    script = script.replace(match.group(0), f'Server("{label}")')
        
        # Convert invalid framework imports to Custom() with auto-downloaded logos
        INVALID_FRAMEWORKS = ["Streamlit", "Gatsby", "Nuxt", "Nuxtjs", "Express"]
        for bad in INVALID_FRAMEWORKS:
            # Remove from import lines
            script = re.sub(rf",\s*{bad}\b", "", script)
            script = re.sub(rf"\b{bad}\s*,\s*", "", script)
            script = re.sub(rf"^from diagrams\.programming\.framework import {bad}\s*\n", "", script, flags=re.MULTILINE)
            
            # Replace usage with Custom() if logo exists, else Server()
            if re.search(rf"\b{bad}\s*\(", script):
                logo_path = f"assets/{bad.lower()}.png"
                abs_path = ensure_logo_exists(logo_path, project_root)
                
                if abs_path:
                    # Ensure Custom is imported
                    if "from diagrams.custom import Custom" not in script:
                        script = re.sub(
                            r"((?:from diagrams[^\n]+\n)+)",
                            lambda m: m.group(0) + "from diagrams.custom import Custom\n",
                            script, count=1,
                        )
                    # Replace framework usage with Custom()
                    script = re.sub(
                        rf"\b{bad}\s*\(([^\)]+)\)",
                        lambda m: f'Custom({m.group(1)}, "{abs_path}")',
                        script,
                    )
                else:
                    # Fallback to Server()
                    script = re.sub(rf"\b{bad}\s*\(", "Server(", script)
        
        # Clean up any empty framework import lines
        script = re.sub(r"^from diagrams\.programming\.framework import\s*$", "", script, flags=re.MULTILINE)

        # 2. Remove invalid imports from diagrams.onprem.database
        INVALID_DB = ["SQLite", "Sqlite", "Chroma", "Pinecone", "Weaviate", "Qdrant", "Redis", "Memcached"]
        for bad in INVALID_DB:
            # Remove from import lines e.g. "PostgreSQL, SQLite" -> "PostgreSQL"
            script = re.sub(rf",\s*{bad}\b", "", script)
            script = re.sub(rf"\b{bad}\s*,\s*", "", script)
            # Remove standalone import of just the bad name
            script = re.sub(rf"^from diagrams\.onprem\.database import {bad}\s*\n", "", script, flags=re.MULTILINE)
            # Replace usage as a node with Server (generic fallback) — only for truly invalid ones
            if bad not in ("Redis", "Memcached"):
                script = re.sub(rf"\b{bad}\s*\(", "Server(", script)

        # 2b. Ensure Redis/Memcached are imported from the correct module
        for inmem in ["Redis", "Memcached"]:
            if re.search(rf"\b{inmem}\s*\(", script):
                correct_import = f"from diagrams.onprem.inmemory import {inmem}"
                if correct_import not in script:
                    # Insert correct import after the last diagrams import line
                    script = re.sub(
                        r"((?:from diagrams[^\n]+\n)+)",
                        lambda m: m.group(0) + correct_import + "\n",
                        script,
                        count=1,
                    )

        # 2b-ii. Remove entirely invalid saas submodules (payment, email, etc.) and replace usages with Storage
        INVALID_SAAS = ["payment", "email", "monitoring", "storage", "compute"]
        for bad_mod in INVALID_SAAS:
            # Find all class names imported from the invalid module
            bad_imports = re.findall(
                rf"from diagrams\.saas\.{bad_mod} import ([^\n]+)",
                script,
            )
            for import_line in bad_imports:
                names = [n.strip() for n in import_line.split(",") if n.strip()]
                for name in names:
                    script = re.sub(rf"\b{name}\s*\(", "Storage(", script)
            script = re.sub(
                rf"^from diagrams\.saas\.{bad_mod} import[^\n]*\n",
                "",
                script,
                flags=re.MULTILINE,
            )
        # Ensure Storage is imported if we just added Storage() calls
        if "Storage(" in script and "from diagrams.generic.storage import Storage" not in script:
            storage_import = "from diagrams.generic.storage import Storage\n"
            if re.search(r"(?:from diagrams[^\n]+\n)+", script):
                script = re.sub(
                    r"((?:from diagrams[^\n]+\n)+)",
                    lambda m: m.group(0) + storage_import,
                    script,
                    count=1,
                )
            else:
                script = storage_import + script

        # 2c. Fix LoadBalancers/LoadBalancer from diagrams.generic.network -> Haproxy from onprem.network
        script = re.sub(
            r"from diagrams\.generic\.network import ([^\n]*\bLoadBalancers?\b[^\n]*)",
            lambda m: self._fix_generic_network_import(m.group(1)),
            script,
        )
        script = re.sub(r"\bLoadBalancers?\s*\(", "Haproxy(", script)

        # 3. Remove duplicate import lines
        seen_imports = set()
        cleaned_lines = []
        for line in script.splitlines():
            stripped = line.strip()
            if stripped.startswith("from diagrams") or stripped.startswith("import "):
                if stripped in seen_imports:
                    continue
                seen_imports.add(stripped)
            cleaned_lines.append(line)
        script = "\n".join(cleaned_lines)

        # 4. Fix empty import statements like "from diagrams.onprem.database import "
        script = re.sub(r"^from \S+ import\s*$", "", script, flags=re.MULTILINE)

        # 5. Fix Cluster("name", bgcolor=...) -> Cluster("name", graph_attr={"bgcolor": ...})
        script = re.sub(
            r'Cluster\(([^,)]+),\s*bgcolor=(["\'][^"\']*)(["\'])\)',
            r'Cluster(\1, graph_attr={"bgcolor": \2\3})',
            script,
        )

        # 6. Fix Server imported from wrong module: generic.compute -> onprem.compute
        script = re.sub(
            r'from diagrams\.generic\.compute import (.*?\bServer\b.*)',
            lambda m: self._fix_generic_compute_import(m.group(1)),
            script,
        )

        # 7. Resolve Custom node image paths to absolute so graphviz finds them
        project_root = str(Path(__file__).resolve().parent.parent.parent)
        def _resolve_custom_path(m):
            label = m.group(1)
            img_path = m.group(2)
            quote = m.group(3)
            if not img_path.startswith("/"):
                abs_path = str(Path(project_root) / img_path)
                return f'Custom({label}, {quote}{abs_path}{quote})'
            return m.group(0)
        script = re.sub(
            r'Custom\(([^,]+),\s*(["\'])([^"\']+)\2\)',
            lambda m: (
                f'Custom({m.group(1)}, "{str(Path(project_root) / m.group(3))}")'
                if not m.group(3).startswith("/") else m.group(0)
            ),
            script,
        )

        return script

    def _fix_generic_network_import(self, names_str: str) -> str:
        """Split a generic.network import: remove LoadBalancers, keep valid ones, add Haproxy to onprem.network."""
        import re
        VALID_GENERIC_NETWORK = {"Firewall", "Router", "Subnet", "Switch", "VPN"}
        names = [n.strip() for n in names_str.split(",") if n.strip()]
        invalid = [n for n in names if n in ("LoadBalancers", "LoadBalancer")]
        valid = [n for n in names if n in VALID_GENERIC_NETWORK]
        lines = []
        if valid:
            lines.append(f"from diagrams.generic.network import {', '.join(valid)}")
        if invalid:
            lines.append("from diagrams.onprem.network import Haproxy")
        return "\n".join(lines) if lines else ""

    def _fix_generic_compute_import(self, names_str: str) -> str:
        """Split a generic.compute import: move Server to onprem.compute, keep Rack in generic.compute."""
        import re
        names = [n.strip() for n in names_str.split(",") if n.strip()]
        onprem = [n for n in names if n == "Server"]
        generic = [n for n in names if n != "Server"]
        lines = []
        if generic:
            lines.append(f"from diagrams.generic.compute import {', '.join(generic)}")
        if onprem:
            lines.append(f"from diagrams.onprem.compute import {', '.join(onprem)}")
        return "\n".join(lines)

    def save_script(self, script: str, output_path: str) -> str:
        """Save the generated script to a file."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(script, encoding="utf-8")
        print(f"✓ Diagram script saved: {output_path}")
        return str(path)

    def execute_script(self, script_path: str, max_retries: int = 3) -> tuple[bool, str]:
        """Execute the generated diagram script with a self-healing retry loop.

        Returns:
            (True, "") on success.
            (False, error_message) if all retries are exhausted — never raises.
        """
        import subprocess

        script_path = Path(script_path)

        for attempt in range(1, max_retries + 1):
            print(f"⚙️  Running diagram script (attempt {attempt}/{max_retries})...")
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
            )
            if result.stdout:
                print(result.stdout, end="")
            if result.stderr:
                print(result.stderr, end="")

            if result.returncode == 0:
                return True, ""

            error_output = (result.stderr or result.stdout or "Unknown error").strip()

            if attempt == max_retries:
                break

            print(f"\n🔧 Fixing error with {self.model} (attempt {attempt}/{max_retries})...")
            current_script = script_path.read_text(encoding="utf-8")
            fix_prompt = f"""The following Python diagram script failed with an error.
Fix the script so it runs without errors. Output ONLY the corrected Python code.

Error:
{error_output}

Script:
{current_script}
"""
            try:
                fixed_script = self._call_llm(fix_prompt)
                fixed_script = self._sanitize_script(fixed_script)
                script_path.write_text(fixed_script, encoding="utf-8")
                print(f"   ✏️  Script updated with fix.")
            except Exception as e:
                return False, f"Could not generate architecture diagram. LLM fix attempt failed: {e}"

        return False, (
            f"Could not generate architecture diagram after {max_retries} attempts. "
            f"Last error: {error_output}\n"
            f"Please try again or simplify your description."
        )

    @staticmethod
    def get_python_interpreter() -> str:
        """Return the current Python interpreter path."""
        return sys.executable
