"""Shared UI components (Darktrace-inspired styling)."""
from __future__ import annotations

import streamlit as st

DARKTRACE_PRIMARY = "#00B4D8"   # cyan tech accent
DARKTRACE_ACCENT = "#FF3DA5"    # magenta highlight
BG_DARK = "#0B0F14"
PANEL = "#11171F"
TEXT_DIM = "#8A95A5"


def inject_css() -> None:
    st.markdown(
        f"""
        <style>
        /* Branded header */
        .dt-brand {{
            display: flex; align-items: center; gap: 12px;
            padding: 8px 0 16px 0; border-bottom: 1px solid #1f2a37;
            margin-bottom: 16px;
        }}
        .dt-brand .logo {{
            width: 32px; height: 32px; border-radius: 6px;
            background: linear-gradient(135deg, {DARKTRACE_PRIMARY}, {DARKTRACE_ACCENT});
            display: inline-block;
        }}
        .dt-brand h1 {{ margin: 0; font-size: 1.4rem; letter-spacing: .5px; }}
        .dt-brand .sub {{ color: {TEXT_DIM}; font-size: .85rem; }}

        /* Metadata card */
        .dt-meta {{
            background: {PANEL};
            border: 1px solid #1f2a37;
            border-radius: 8px;
            padding: 12px 14px;
            margin-top: 8px;
        }}
        .dt-meta .row {{ display: flex; justify-content: space-between; padding: 2px 0; }}
        .dt-meta .k {{ color: {TEXT_DIM}; }}
        .dt-meta .v {{ color: #E6EDF3; font-weight: 600; }}
        .dt-pill {{
            display: inline-block; padding: 2px 8px; border-radius: 999px;
            background: rgba(0,180,216,.12); color: {DARKTRACE_PRIMARY};
            font-size: .75rem; font-weight: 600; letter-spacing: .3px;
        }}
        .dt-pill.warn {{ background: rgba(255,61,165,.12); color: {DARKTRACE_ACCENT}; }}
        code {{ color: {DARKTRACE_PRIMARY} !important; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def brand_header(title: str, subtitle: str = "") -> None:
    inject_css()
    st.markdown(
        f"""
        <div class="dt-brand">
            <span class="logo"></span>
            <div>
                <h1>{title}</h1>
                <div class="sub">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chat_history(messages: list[dict[str, str]]) -> None:
    """Render past messages (skipping system)."""
    for m in messages:
        if m["role"] == "system":
            continue
        with st.chat_message(m["role"]):
            st.markdown(m["content"])


def render_metadata(
    *,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    latency_ms: float,
    extra: dict[str, str] | None = None,
) -> None:
    rows = [
        ("Model that answered", f"<code>{model}</code>"),
        ("Prompt tokens", f"{prompt_tokens}"),
        ("Completion tokens", f"{completion_tokens}"),
        ("Total tokens", f"{total_tokens}"),
        ("Latency", f"{latency_ms:.0f} ms"),
    ]
    if extra:
        rows.extend(extra.items())
    html_rows = "".join(
        f'<div class="row"><span class="k">{k}</span><span class="v">{v}</span></div>'
        for k, v in rows
    )
    st.markdown(f'<div class="dt-meta">{html_rows}</div>', unsafe_allow_html=True)
