"""Demo 3 · APIM with subscription keys (FULL vs LIMITED)."""
from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from lib.apim import AVAILABLE_MODELS, build_preview, chat_completion, mask_key
from lib.ui import brand_header, render_chat_history, render_metadata

load_dotenv()

st.set_page_config(
    page_title="Demo 3 · APIM + Subscriptions", page_icon="🔐", layout="wide"
)
brand_header(
    "Demo 3 · APIM + Subscriptions",
    "Calls to <code>/paysmartai</code> with two sub-keys: "
    "<span class='dt-pill'>FULL</span> allows every model · "
    "<span class='dt-pill warn'>LIMITED</span> only allows <code>gpt-4.1-mini</code>.",
)

SESSION_KEY = "demo3_messages"
SYSTEM_PROMPT = "You are a helpful, concise assistant."
if SESSION_KEY not in st.session_state:
    st.session_state[SESSION_KEY] = [{"role": "system", "content": SYSTEM_PROMPT}]
if "demo3_last_meta" not in st.session_state:
    st.session_state["demo3_last_meta"] = None

api_path = os.environ.get("APIM_PATH_SUB", "/paysmartai")
key_full = os.environ.get("APIM_SUB_KEY_FULL", "")
key_limited = os.environ.get("APIM_SUB_KEY_LIMITED", "")

with st.sidebar:
    st.subheader("⚙️ Settings")
    tier = st.radio(
        "Subscription",
        options=["FULL", "LIMITED"],
        help="FULL: access to all 5 models · LIMITED: only gpt-4.1-mini",
        horizontal=True,
    )
    active_key = key_full if tier == "FULL" else key_limited
    if not active_key:
        st.warning(
            f"`APIM_SUB_KEY_{tier}` is not set in `.env`. "
            "Create the subscription in the APIM portal and paste the value."
        )

    model = st.selectbox("Model", AVAILABLE_MODELS, index=1)
    if tier == "LIMITED" and model != "gpt-4.1-mini":
        st.info(
            "With LIMITED, APIM will reject this model. Useful to demo the block."
        )

    if st.button("🧹 Clear conversation", use_container_width=True):
        st.session_state[SESSION_KEY] = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.session_state["demo3_last_meta"] = None
        st.rerun()

col_chat, col_meta = st.columns([3, 2], gap="large")

with col_chat:
    st.markdown(f"#### 💬 Conversation · `{tier}` → `{model}`")
    render_chat_history(st.session_state[SESSION_KEY])

    if prompt := st.chat_input("Type your question…"):
        if not active_key:
            st.error("Set the subscription key in `.env` before calling.")
            st.stop()
        st.session_state[SESSION_KEY].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner(f"APIM ({tier}) → {model}…"):
                result = chat_completion(
                    st.session_state[SESSION_KEY],
                    model=model,
                    api_path=api_path,
                    subscription_key=active_key,
                )
            if result.ok:
                st.markdown(result.content)
            else:
                st.error(f"❌ {result.error or 'Unknown error'}")
                if result.status_code in (401, 403):
                    st.caption(
                        "💡 This is exactly what we are demonstrating: the APIM "
                        "policy has blocked this model for your tier."
                    )
        if result.ok:
            st.session_state[SESSION_KEY].append(
                {"role": "assistant", "content": result.content}
            )
        else:
            st.session_state[SESSION_KEY].pop()
        st.session_state["demo3_last_meta"] = result
        st.rerun()

with col_meta:
    st.markdown("#### 📡 Outgoing request")
    preview = build_preview(
        st.session_state[SESSION_KEY] + [{"role": "user", "content": "<your message>"}],
        model=model,
        api_path=api_path,
        subscription_key=active_key or "<missing-key>",
    )
    # Mask the key in the visual preview
    visible_headers = dict(preview.headers)
    if "Ocp-Apim-Subscription-Key" in visible_headers:
        visible_headers["Ocp-Apim-Subscription-Key"] = mask_key(active_key)
    st.code(f"{preview.method} {preview.url}", language="http")
    st.markdown("**Headers**")
    st.json(visible_headers)
    st.markdown("**Body**")
    st.json({k: v if k != "messages" else "[…]" for k, v in preview.body_preview.items()})
    st.caption(
        "👉 Switch FULL/LIMITED and models to see how APIM enforces tier-based access "
        "via the policy (the model goes in the body, the key in the header)."
    )

    st.markdown("#### 📊 Last response")
    meta = st.session_state["demo3_last_meta"]
    if meta is None:
        st.caption("No responses yet.")
    elif meta.ok:
        render_metadata(
            model=meta.model,
            prompt_tokens=meta.prompt_tokens,
            completion_tokens=meta.completion_tokens,
            total_tokens=meta.total_tokens,
            latency_ms=meta.latency_ms,
            extra={"HTTP status": f"{meta.status_code}", "Tier": tier},
        )
        with st.expander("View raw response (JSON)"):
            st.json(meta.raw)
    else:
        st.error(f"HTTP {meta.status_code} · {meta.error}")
        with st.expander("View raw response"):
            st.json(meta.raw or {})
