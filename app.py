"""Entry point for the multi-page Streamlit app."""
from __future__ import annotations

from dotenv import load_dotenv
import streamlit as st

from src.ui import brand_header

load_dotenv()

st.set_page_config(
    page_title="Foundry Model Selection · Azure AI Demos",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

brand_header(
    "Foundry Model Selection · Azure AI Demos",
    "Three scenarios showcasing Foundry Model Router and Azure API Management",
)

st.markdown(
    """
### Available scenarios

Use the sidebar navigation to open each demo:

| Demo | What it shows |
| --- | --- |
| **🤖 1 · Model Router** | Direct call to Foundry using the `azure-ai-projects` ≥ 2.0 SDK. The `model-router` deployment dynamically picks the best model for each query. We display the actual model that answered, tokens and latency. |
| **🌐 2 · APIM (no sub)** | Same Foundry, but calls go through Azure API Management (`/smartai`, open). The client picks one of 5 models and we show the exact URL and headers being sent live. |
| **🔐 3 · APIM + Subscriptions** | Calls to `/paysmartai`. Two subscription keys (FULL and LIMITED) — with LIMITED, APIM rejects any model other than `gpt-4.1-mini`. |

> **Foundry auth**: `DefaultAzureCredential` (run `az login` before starting).
"""
)

st.info(
    "First run: copy `.env.example` to `.env`, fill in the APIM "
    "subscription keys and run `az login` for Foundry."
)
