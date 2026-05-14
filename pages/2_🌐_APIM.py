"""Demo 2 · Chat against APIM (no subscription key) with model picker."""
from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from lib.apim import AVAILABLE_MODELS, build_preview, chat_completion
from lib.ui import brand_header, render_chat_history, render_metadata

load_dotenv()

st.set_page_config(page_title="Demo 2 · APIM", page_icon="🌐", layout="wide")
brand_header(
    "Demo 2 · Azure API Management",
    "Same Foundry, but calls go through APIM (<code>/smartai</code>, no subscription).",
)

SESSION_KEY = "demo2_messages"
SYSTEM_PROMPT = "You are a helpful, concise assistant."
if SESSION_KEY not in st.session_state:
    st.session_state[SESSION_KEY] = [{"role": "system", "content": SYSTEM_PROMPT}]
if "demo2_last_meta" not in st.session_state:
    st.session_state["demo2_last_meta"] = None

api_path = os.environ.get("APIM_PATH_NOSUB", "/smartai")

with st.sidebar:
    st.subheader("⚙️ Settings")
    model = st.selectbox("Model", AVAILABLE_MODELS, index=1)
    if st.button("🧹 Clear conversation", use_container_width=True):
        st.session_state[SESSION_KEY] = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.session_state["demo2_last_meta"] = None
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
            with st.spinner(f"Calling APIM → {model}…"):
                result = chat_completion(
                    st.session_state[SESSION_KEY],
                    model=model,
                    api_path=api_path,
                )
            if result.ok:
                st.markdown(result.content)
            else:
                st.error(f"❌ {result.error or 'Unknown error'}")
        if result.ok:
            st.session_state[SESSION_KEY].append(
                {"role": "assistant", "content": result.content}
            )
        else:
            st.session_state[SESSION_KEY].pop()  # rollback user msg
        st.session_state["demo2_last_meta"] = result
        st.rerun()

with col_meta:
    st.markdown("#### 📡 Outgoing request")
    preview = build_preview(
        st.session_state[SESSION_KEY] + [{"role": "user", "content": "<your message>"}],
        model=model,
        api_path=api_path,
    )
    st.code(f"{preview.method} {preview.url}", language="http")
    st.markdown("**Headers**")
    st.json(preview.headers)
    st.markdown("**Body**")
    st.json({k: v if k != "messages" else "[…]" for k, v in preview.body_preview.items()})
    st.caption(
        "👉 The URL is fixed — the model goes in the JSON body. "
        "APIM reads it, routes to the right Foundry deployment and authenticates with Managed Identity."
    )

    st.markdown("#### 📊 Last response")
    meta = st.session_state["demo2_last_meta"]
    if meta is None:
        st.caption("No responses yet.")
    elif meta.ok:
        render_metadata(
            model=meta.model,
            prompt_tokens=meta.prompt_tokens,
            completion_tokens=meta.completion_tokens,
            total_tokens=meta.total_tokens,
            latency_ms=meta.latency_ms,
            extra={"HTTP status": f"{meta.status_code}"},
        )
        with st.expander("View raw response (JSON)"):
            st.json(meta.raw)
    else:
        st.error(f"HTTP {meta.status_code} · {meta.error}")
        with st.expander("View raw response"):
            st.json(meta.raw or {})
