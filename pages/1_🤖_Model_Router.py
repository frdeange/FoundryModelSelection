"""Demo 1 · Conversational chat against Foundry Model Router (direct SDK)."""
from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from lib.foundry import chat_completion
from lib.ui import brand_header, render_chat_history, render_metadata

load_dotenv()

st.set_page_config(page_title="Demo 1 · Model Router", page_icon="🤖", layout="wide")
brand_header(
    "Demo 1 · Foundry Model Router",
    "Direct chat against the <code>model-router</code> deployment on Azure AI Foundry "
    "(<code>azure-ai-projects</code> SDK ≥ 2.0).",
)

SESSION_KEY = "demo1_messages"
SYSTEM_PROMPT = "You are a helpful, concise assistant."
if SESSION_KEY not in st.session_state:
    st.session_state[SESSION_KEY] = [{"role": "system", "content": SYSTEM_PROMPT}]
if "demo1_last_meta" not in st.session_state:
    st.session_state["demo1_last_meta"] = None

with st.sidebar:
    st.subheader("⚙️ Settings")
    deployment = st.text_input(
        "Deployment",
        value=os.environ.get("FOUNDRY_DEPLOYMENT_ROUTER", "model-router"),
        help="Usually `model-router`. Point to another deployment to compare.",
    )
    if st.button("🧹 Clear conversation", use_container_width=True):
        st.session_state[SESSION_KEY] = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.session_state["demo1_last_meta"] = None
        st.rerun()

col_chat, col_meta = st.columns([3, 2], gap="large")

with col_chat:
    st.markdown("#### 💬 Conversation")
    render_chat_history(st.session_state[SESSION_KEY])

    if prompt := st.chat_input("Type your question…"):
        st.session_state[SESSION_KEY].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Calling Foundry…"):
                try:
                    result = chat_completion(
                        st.session_state[SESSION_KEY],
                        deployment=deployment,
                    )
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Error calling Foundry: {exc}")
                    st.session_state[SESSION_KEY].pop()  # rollback user msg
                    st.stop()
            st.markdown(result.content)
        st.session_state[SESSION_KEY].append(
            {"role": "assistant", "content": result.content}
        )
        st.session_state["demo1_last_meta"] = result
        st.rerun()

with col_meta:
    st.markdown("#### 📊 Last response metadata")
    meta = st.session_state["demo1_last_meta"]
    if meta is None:
        st.caption("No responses yet. Send a message to see the metadata.")
    else:
        render_metadata(
            model=meta.model,
            prompt_tokens=meta.prompt_tokens,
            completion_tokens=meta.completion_tokens,
            total_tokens=meta.total_tokens,
            latency_ms=meta.latency_ms,
        )
        with st.expander("View raw response (JSON)"):
            st.json(meta.raw)
