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
# you can reuse the same client to call different deployments on the fly; no need to create a new client for each deployment and you
# can change the model at runtime based on the query or your app logic. Here we call a more complex model, but you can switch to a simpler one by changing the `model` parameter.
# In this case you see I have choosen to always call the `model-router` deployment, which dynamically routes the request to different models itself based on the query and other factors 
with project_client.get_openai_client() as openai_client:
    response = openai_client.responses.create(
        model=ROUTER_DEPLOYMENT,
        input="What is the size of UK in square miles?",
    )
    print(f"Routed model: {response.model}")
    print(f"Response output: {response.output_text}")
