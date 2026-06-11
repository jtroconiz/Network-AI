import json
import os

import requests
import streamlit as st
from requests.exceptions import ChunkedEncodingError

from api_url import default_api_base_url
from components.branding import PAGE_ICON, render_sidebar_branding
from components.styles import apply_professional_styles

st.set_page_config(page_title="Chat - network-ai-lab", page_icon=PAGE_ICON, layout="wide")
apply_professional_styles()
st.title("Chat")
st.markdown(
    '<div class="jtd-card"><span class="jtd-muted">'
    "Ask networking questions in plain language, or use the agent to check the lab."
    "</span></div>",
    unsafe_allow_html=True,
)

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:0.6b")
API_URL = default_api_base_url()


@st.cache_data(ttl=30)
def get_ollama_models():
    try:
        resp = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        if resp.status_code == 200:
            return [m["name"] for m in resp.json().get("models", [])]
    except Exception:
        pass
    return []


with st.expander("Chat settings", expanded=False):
    chat_mode = st.radio(
        "Mode",
        ["Chat (direct LLM)", "Network Agent (MCP tools)"],
        help="Network Agent uses Ollama + MCP to query the real lab devices.",
        horizontal=True,
    )
    if chat_mode == "Network Agent (MCP tools)":
        st.caption("Agent can query spine1, spine2, leaf1, leaf2 (BGP, interfaces, health, config).")
    available_models = get_ollama_models()
    c1, c2 = st.columns(2)
    with c1:
        if available_models:
            default_idx = next((i for i, m in enumerate(available_models) if m == DEFAULT_MODEL), 0)
            model = st.selectbox("Model", available_models, index=default_idx)
        else:
            st.warning("No Ollama models found.")
            model = st.text_input("Model name", value=DEFAULT_MODEL)
    with c2:
        temperature = st.slider("Temperature", 0.0, 1.0, 0.3)
        max_tokens = st.slider(
            "Max output tokens",
            min_value=4096,
            max_value=8192,
            value=4096,
            step=512,
            help="Upper bound for the model's reply length (num_predict).",
        )
        num_ctx = st.slider(
            "Context / session (tokens)",
            min_value=32768,
            max_value=65536,
            value=32768,
            step=8192,
            help="Context window the model keeps in memory (num_ctx). "
            "Bigger = more history, but more RAM/VRAM.",
        )
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# --- Chat history ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask a networking question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""
        try:
            if chat_mode == "Network Agent (MCP tools)":
                placeholder.markdown("*Agent thinking... querying devices...*")
                resp = requests.post(
                    f"{API_URL}/agent/ask",
                    json={"question": prompt},
                    timeout=600,
                )
                resp.raise_for_status()
                data = resp.json()
                if "error" in data:
                    full_response = f"**Agent error:** {data['error']}"
                else:
                    full_response = data.get("answer", "No response from agent")
                placeholder.markdown(full_response)
            else:
                placeholder.markdown(
                    "*Calling Ollama... the model may be loading or in thinking mode.*"
                )
                resp = requests.post(
                    f"{OLLAMA_URL}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": True,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens,
                            "num_ctx": num_ctx,
                        },
                    },
                    stream=True,
                    timeout=(10, 1800),
                )
                resp.raise_for_status()
                done_reason = None
                try:
                    for line in resp.iter_lines(chunk_size=1):
                        if not line:
                            continue
                        try:
                            chunk = json.loads(line)
                        except Exception:
                            continue
                        if chunk.get("error"):
                            raise RuntimeError(f"Ollama error: {chunk['error']}")
                        token = chunk.get("response", "")
                        if token:
                            full_response += token
                            placeholder.markdown(full_response + "▌")
                        if chunk.get("done", False):
                            done_reason = chunk.get("done_reason") or chunk.get("stop_reason")
                            break
                except ChunkedEncodingError as e:
                    full_response += f"\n\n---\nStream ended unexpectedly. Partial output shown.\nDetails: {e}\n"
                if done_reason and done_reason not in ("stop", "eos"):
                    full_response += f"\n\n---\nStopped early: `{done_reason}` (try increasing Max tokens).\n"
                placeholder.markdown(full_response)
        except requests.exceptions.ReadTimeout:
            full_response = (
                "Error: Timed out waiting for Ollama. Try `/no_think`, a shorter answer, "
                "or reduce Max tokens."
            )
            placeholder.markdown(full_response)
        except requests.exceptions.ConnectionError as e:
            full_response = f"Error: Connection dropped while streaming from Ollama.\n\nDetails: {e}"
            placeholder.markdown(full_response)
        except Exception as e:
            full_response = f"Error: {e}"
            placeholder.markdown(full_response)

        st.session_state.messages.append({"role": "assistant", "content": full_response})

render_sidebar_branding()
