import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from dotenv import load_dotenv

load_dotenv()

PROJECT_ENDPOINT=os.getenv("FOUNDRY_PROJECT_ENDPOINT")

COMPLEX_MODEL=os.getenv("FOUNDRY_DEPLOYMENT_OPENAI52")
SIMPLY_MODEL=os.getenv("FOUNDRY_DEPLOYMENT_OPENAI41")

project_client = AIProjectClient(
  endpoint=PROJECT_ENDPOINT,
  credential=DefaultAzureCredential())

with project_client.get_openai_client() as openai_client:
    response = openai_client.responses.create(
        model=COMPLEX_MODEL,
        input="What is the size of UK in square miles?",
    )
    print(f"Response output: {response.output_text}")