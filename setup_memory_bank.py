"""Requires: pip install "google-cloud-aiplatform[agent_engines]"
One-time: create a Vertex AI Agent Engine with Memory Bank (needs a Google Cloud project,
`gcloud auth application-default login`, and the Vertex AI API enabled).
Prints the AGENT_ENGINE_ID to put in .env."""
import os

import vertexai
from dotenv import load_dotenv

load_dotenv()
client = vertexai.Client(project=os.environ["GOOGLE_CLOUD_PROJECT"],
                         location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"))
engine = client.agent_engines.create()
print("AGENT_ENGINE_ID =", engine.api_resource.name.split("/")[-1])
