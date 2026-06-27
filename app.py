import streamlit as st
import requests

BASE_URL = "http://localhost:8000"

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ShopMind AI",
    page_icon="🛍️",
    layout="centered"
)

st.title("🛍️ ShopMind AI")
st.caption("E-commerce Intelligent Assistant — ask anything about orders, policies, products")

# ── Chat History ──────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# Purane messages show karo
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("meta"):
            with st.expander("Details"):
                st.json(msg["meta"])

# ── Input ─────────────────────────────────────────────────────────────────────
if question := st.chat_input("Ask me anything..."):

    # User message show karo
    with st.chat_message("user"):
        st.markdown(question)
    st.session_state.messages.append({"role": "user", "content": question})

    # API call karo
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{BASE_URL}/chat",
                    json={"question": question}
                )
                data = response.json()

                # Answer show karo
                st.markdown(data["answer"])

                # Metadata show karo
                meta = {}
                if data["tool_used"]:
                    meta["tool_used"] = data["tool_used"]
                if data["generated_sql"]:
                    meta["sql"] = data["generated_sql"]
                if data["sources"]:
                    meta["sources"] = list(set(data["sources"]))

                if meta:
                    with st.expander("Details"):
                        st.json(meta)

                st.session_state.messages.append({
                    "role":    "assistant",
                    "content": data["answer"],
                    "meta":    meta
                })

            except Exception as e:
                st.error(f"Server not reachable — make sure FastAPI is running\n{e}")