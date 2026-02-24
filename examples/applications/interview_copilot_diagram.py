from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import Users, Client
from diagrams.programming.framework import Fastapi, React
from diagrams.programming.language import Python
from diagrams.onprem.compute import Server
from diagrams.custom import Custom
from diagrams.onprem.database import PostgreSQL
from diagrams.onprem.network import Internet
from diagrams.saas.chat import Slack
import os

graph_attr = {
    "fontsize": "14",
    "bgcolor": "white",
    "pad": "0.5",
    "nodesep": "1.0",
    "ranksep": "1.5",
    "splines": "ortho",
}

node_attr = {
    "fontsize": "13",
    "height": "1.4",
    "width": "1.4",
    "style": "rounded",
    "fixedsize": "true",
}

edge_attr = {
    "color": "#2D3436",
}

with Diagram(
    "Interview Copilot Architecture",
    filename="../../output/interview_copilot",
    outformat=["png", "dot"],
    show=False,
    direction="TB",
    graph_attr=graph_attr,
    node_attr=node_attr,
    edge_attr=edge_attr,
):
    
    # User
    user = Users("Interview\nCandidate")
    
    with Cluster("Frontend Layer"):
        web_ui = Client("Web Browser\n(HTML/CSS/JS)")
        microphone = Custom("Microphone\nInput", "./icons/microphone.png") if os.path.exists("./icons/microphone.png") else Client("Audio Input")
    
    with Cluster("Backend Services"):
        with Cluster("FastAPI Server"):
            fastapi_server = Fastapi("FastAPI\nWebSocket Server")
            server_py = Python("server.py")
            
        with Cluster("Core Components"):
            ai_assistant = Python("AI Assistant\n(ai_assistant.py)")
            deepgram_client = Python("Deepgram Client\n(deepgram_client.py)")
            config = Python("Configuration\n(config.py)")
    
    with Cluster("Knowledge Base"):
        resume = PostgreSQL("Resume\n(resume.txt)")
        projects = PostgreSQL("Projects\n(projects.json)")
        skills = PostgreSQL("Skills\n(skills.json)")
        questions = PostgreSQL("Common Questions\n(common_questions.json)")
    
    with Cluster("External APIs"):
        deepgram_api = Internet("Deepgram API\n(Speech-to-Text)")
        openai_api = Internet("OpenAI API\n(GPT-4)")
    
    with Cluster("Processing Pipeline"):
        transcription = Server("Real-time\nTranscription")
        question_analysis = Server("Question\nClassification")
        context_retrieval = Server("Knowledge\nRetrieval")
        response_gen = Server("AI Response\nGeneration")
    
    # User interactions
    user >> Edge(label="speaks") >> microphone
    user >> Edge(label="views") >> web_ui
    
    # Frontend to Backend
    microphone >> Edge(label="audio stream") >> web_ui
    web_ui >> Edge(label="WebSocket\n(audio data)") >> fastapi_server
    fastapi_server >> Edge(label="suggestions\n& transcripts") >> web_ui
    
    # Backend internal flow
    fastapi_server >> server_py
    server_py >> Edge(label="uses") >> config
    server_py >> Edge(label="manages") >> deepgram_client
    server_py >> Edge(label="manages") >> ai_assistant
    
    # Transcription flow
    deepgram_client >> Edge(label="audio stream") >> deepgram_api
    deepgram_api >> Edge(label="transcribed text") >> transcription
    transcription >> Edge(label="question text") >> question_analysis
    
    # AI processing flow
    question_analysis >> Edge(label="classified question") >> context_retrieval
    
    # Knowledge base access
    context_retrieval >> Edge(label="query") >> resume
    context_retrieval >> Edge(label="query") >> projects
    context_retrieval >> Edge(label="query") >> skills
    context_retrieval >> Edge(label="query") >> questions
    
    # Response generation
    resume >> Edge(label="relevant info") >> response_gen
    projects >> Edge(label="relevant info") >> response_gen
    skills >> Edge(label="relevant info") >> response_gen
    questions >> Edge(label="patterns") >> response_gen
    
    context_retrieval >> Edge(label="context") >> ai_assistant
    ai_assistant >> Edge(label="prompt") >> openai_api
    openai_api >> Edge(label="AI response") >> response_gen
    response_gen >> Edge(label="suggestions") >> fastapi_server

print("✓ PNG and DOT files generated in output/")

# Convert DOT to Draw.io
try:
    import subprocess
    dot_file = "../../output/interview_copilot.dot"
    drawio_file = "../../output/interview_copilot.drawio"
    
    result = subprocess.run(
        ["graphviz2drawio", dot_file, "-o", drawio_file],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print(f"Converted file: {drawio_file}")
        print(f"✓ Draw.io file generated: {drawio_file}")
    else:
        print(f"Warning: Could not convert to Draw.io format")
        if result.stderr:
            print(f"Error: {result.stderr}")
except Exception as e:
    print(f"Note: Draw.io conversion skipped ({str(e)})")

print("\nGenerated files:")
print("  - output/interview_copilot.png")
print("  - output/interview_copilot.dot")
print("  - output/interview_copilot.drawio")
