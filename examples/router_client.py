"""Minimal client that always calls the Foundry model-router deployment.

The application code does not pick a model: Foundry's `model-router`
deployment decides at runtime which underlying model answers the request.
"""

import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

PROJECT_ENDPOINT = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
ROUTER_DEPLOYMENT = os.getenv("FOUNDRY_DEPLOYMENT_ROUTER")

project_client = AIProjectClient(
    endpoint=PROJECT_ENDPOINT,
    credential=DefaultAzureCredential(),
)

with project_client.get_openai_client() as openai_client:
    response = openai_client.responses.create(
        model=ROUTER_DEPLOYMENT,
        input="What is the size of UK in square miles?",
    )
    print(f"Routed model: {response.model}")
    print(f"Response output: {response.output_text}")
