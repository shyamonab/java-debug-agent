import streamlit as st
import requests

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Java Debugging Assistant",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Space+Grotesk:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif;
    }

    /* Dark background */
    .stApp {
        background-color: #0d1117;
        color: #e6edf3;
    }

    /* Header */
    .app-header {
        text-align: center;
        padding: 2rem 0 1rem 0;
    }
    .app-header h1 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.8rem;
        font-weight: 700;
        color: #f0883e;
        letter-spacing: -1px;
        margin: 0;
    }
    .app-header p {
        color: #8b949e;
        font-size: 1rem;
        margin-top: 0.4rem;
    }
    .coffee-icon {
        font-size: 3rem;
        display: block;
        margin-bottom: 0.5rem;
    }

    /* Cards */
    .result-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1.2rem;
    }
    .result-card h3 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 0.7rem;
    }
    .card-issues h3   { color: #f85149; }
    .card-code h3     { color: #3fb950; }
    .card-explain h3  { color: #58a6ff; }

    .result-card p, .result-card pre {
        color: #c9d1d9;
        font-size: 0.95rem;
        line-height: 1.6;
        white-space: pre-wrap;
        margin: 0;
    }
    .result-card pre {
        font-family: 'JetBrains Mono', monospace;
        background: #0d1117;
        border: 1px solid #21262d;
        border-radius: 6px;
        padding: 1rem;
        font-size: 0.85rem;
        overflow-x: auto;
    }

    /* Textarea styling */
    textarea {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.875rem !important;
        background-color: #161b22 !important;
        color: #c9d1d9 !important;
        border: 1px solid #30363d !important;
        border-radius: 8px !important;
    }
    textarea:focus {
        border-color: #f0883e !important;
        box-shadow: 0 0 0 3px rgba(240,136,62,0.15) !important;
    }

    /* Input */
    .stTextInput input {
        background-color: #161b22 !important;
        color: #c9d1d9 !important;
        border: 1px solid #30363d !important;
        border-radius: 8px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.875rem !important;
    }
    .stTextInput input:focus {
        border-color: #f0883e !important;
    }

    /* Labels */
    label, .stTextInput label, .stTextArea label {
        color: #8b949e !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }

    /* Button */
    .stButton > button {
        background: linear-gradient(135deg, #f0883e, #e05c00);
        color: white;
        border: none;
        border-radius: 8px;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 1rem;
        padding: 0.65rem 2.5rem;
        letter-spacing: 0.5px;
        transition: all 0.2s ease;
        width: 100%;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(240,136,62,0.35);
    }
    .stButton > button:active {
        transform: translateY(0);
    }

    /* Divider */
    hr {
        border-color: #21262d;
        margin: 1.5rem 0;
    }

    /* Alert / info */
    .stAlert {
        border-radius: 8px !important;
    }

    /* Spinner */
    .stSpinner > div {
        border-top-color: #f0883e !important;
    }

    /* Column gap */
    [data-testid="column"] { padding: 0 0.75rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="app-header">
      <span class="coffee-icon">☕</span>
      <h1>Java Debugging Assistant</h1>
      <p>Paste your Java code, hit <strong>Debug</strong>, and get instant AI-powered analysis.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown("---")

# ── Layout ────────────────────────────────────────────────────────────────────
left, right = st.columns([1, 1], gap="large")

with left:
    st.markdown("#### 📋 Your Java Code")
    java_code = st.text_area(
        "Java code",
        height=320,
        placeholder="public class Main {\n    public static void main(String[] args) {\n        // paste your code here\n    }\n}",
        label_visibility="collapsed",
    )

    st.markdown("#### ⚠️ Error Message (optional)")
    error_msg = st.text_input(
        "Error message",
        placeholder="e.g. NullPointerException at line 12",
        label_visibility="collapsed",
    )

    debug_btn = st.button("🔍 Debug Code")

# ── Logic ─────────────────────────────────────────────────────────────────────
with right:
    st.markdown("#### 🔎 Analysis Results")

    if debug_btn:
        if not java_code.strip():
            st.warning("⚠️  Please paste some Java code before debugging.")
        else:
            with st.spinner("Analyzing your code…"):
                try:
                    payload = {"code": java_code}
                    if error_msg.strip():
                        payload["error"] = error_msg.strip()

                    response = requests.post(
                        "http://localhost:8000/debug",
                        json=payload,
                        timeout=90,
                    )
                    response.raise_for_status()
                    result = response.json()

                    # Issues card
                    st.markdown(
                        f"""
                        <div class="result-card card-issues">
                            <h3>🐛 Issues Found</h3>
                            <p>{result['issues']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    # Fixed code card
                    fixed = result.get("fixed_code", "").strip()
                    if fixed:
                        st.markdown(
                            f"""
                            <div class="result-card card-code">
                                <h3>✅ Fixed Code</h3>
                                <pre>{fixed}</pre>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    # Explanation card
                    st.markdown(
                        f"""
                        <div class="result-card card-explain">
                            <h3>💡 Explanation</h3>
                            <p>{result['explanation']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                except requests.exceptions.ConnectionError:
                    st.error(
                        "❌ Cannot connect to the backend. "
                        "Make sure the FastAPI server is running:\n\n"
                        "`cd backend && uvicorn main:app --reload`"
                    )
                except requests.exceptions.Timeout:
                    st.error("⏱️ The request timed out. Please try again.")
                except requests.exceptions.HTTPError as e:
                    detail = ""
                    try:
                        detail = e.response.json().get("detail", "")
                    except Exception:
                        pass
                    st.error(f"❌ Backend error: {detail or str(e)}")
                except Exception as e:
                    st.error(f"❌ Unexpected error: {str(e)}")
    else:
        st.markdown(
            """
            <div class="result-card" style="min-height: 200px; display:flex; align-items:center;
                 justify-content:center; border-style: dashed; border-color:#30363d;">
              <p style="color:#484f58; text-align:center; font-size:0.95rem;">
                Results will appear here after you click<br>
                <strong style="color:#8b949e;">🔍 Debug Code</strong>
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
