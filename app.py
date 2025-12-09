
import os
import requests
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

st.set_page_config(page_title="SustainPro.ai | Gumroad‑Gated GPT", page_icon="🌱")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
GUMROAD_PRODUCT_PERMALINK = os.getenv("GUMROAD_PRODUCT_PERMALINK")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "license_key" not in st.session_state:
    st.session_state.license_key = ""

if "license_valid" not in st.session_state:
    st.session_state.license_valid = False

def verify_gumroad_license(license_key: str):
    """
    Verify a Gumroad license key for a specific product permalink.
    Returns (is_valid: bool, message: str, payload: dict | None)
    """
    if not GUMROAD_PRODUCT_PERMALINK:
        return False, "Server is missing GUMROAD_PRODUCT_PERMALINK env variable.", None

    url = "https://api.gumroad.com/v2/licenses/verify"
    data = {
        "product_permalink": GUMROAD_PRODUCT_PERMALINK,
        "license_key": license_key.strip(),
        "increment_uses_count": "true",
    }

    try:
        resp = requests.post(url, data=data, timeout=10)
    except Exception as e:
        return False, f"Error contacting Gumroad: {e}", None

    if resp.status_code != 200:
        return False, f"Gumroad responded with status {resp.status_code}", None

    try:
        payload = resp.json()
    except Exception:
        return False, "Could not parse Gumroad response as JSON.", None

    if not payload.get("success"):
        return False, payload.get("message", "License key is invalid."), payload

    purchase = payload.get("purchase", {})

    # Basic checks for subscription status
    refunded = purchase.get("refunded")
    chargebacked = purchase.get("chargebacked")
    subscription = purchase.get("subscription")

    if refunded or chargebacked:
        return False, "This license is refunded or chargebacked.", payload

    # If product is a subscription, make sure it is still active
    if subscription is not None:
        cancelled_at = subscription.get("cancelled_at")
        ended_at = subscription.get("ended_at")

        if cancelled_at or ended_at:
            return False, "Subscription for this license is no longer active.", payload

    return True, "License verified. Subscription is active.", payload

def ensure_openai_client():
    if not OPENAI_API_KEY:
        st.error("Missing OPENAI_API_KEY. Set it in your environment or .env file.")
        st.stop()
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception as e:
        st.error(f"Error initializing OpenAI client: {e}")
        st.stop()
    return client

st.title("🌱 SustainPro.ai")
st.caption("Access gated via Gumroad monthly subscription")

with st.sidebar:
    st.subheader("Subscription & Access")

    if GUMROAD_PRODUCT_PERMALINK:
        checkout_url = f"https://gumroad.com/l/{GUMROAD_PRODUCT_PERMALINK}"
        st.markdown("**Step 1 – Subscribe on Gumroad**")
        st.write("Click below to purchase or manage your monthly subscription:")
        st.link_button("Go to Gumroad Checkout", url=checkout_url, use_container_width=True)
    else:
        st.warning("GUMROAD_PRODUCT_PERMALINK is not configured on the server.")

    st.markdown("---")
    st.markdown("**Step 2 – Enter your Gumroad license key**")
    license_input = st.text_input(
        "License key",
        type="password",
        value=st.session_state.license_key,
        help="After purchase, Gumroad emails you a license key. Paste it here."
    )
    if license_input != st.session_state.license_key:
        st.session_state.license_key = license_input

    if st.button("Verify license", use_container_width=True):
        if not st.session_state.license_key:
            st.error("Please enter a license key first.")
        else:
            with st.spinner("Verifying license with Gumroad..."):
                ok, msg, payload = verify_gumroad_license(st.session_state.license_key)
            st.session_state.license_valid = ok
            if ok:
                st.success(msg)
            else:
                st.error(msg)

    if st.session_state.license_valid:
        st.success("Access granted ✅")
    else:
        st.info("You must have an active Gumroad subscription to use SustainPro.ai.")

    st.markdown("---")
    st.markdown("**Server configuration**")
    st.write(f"OpenAI model: `{OPENAI_MODEL}`")

if not st.session_state.license_valid:
    st.info("Subscribe and verify your license in the sidebar to unlock the SustainPro.ai assistant.")
    st.stop()

client = ensure_openai_client()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Ask SustainPro.ai about sustainability, ESG, decarbonization, and more…")

if user_input:
    # Re-verify license on each request to enforce live access control
    ok, msg, payload = verify_gumroad_license(st.session_state.license_key)
    if not ok:
        st.session_state.license_valid = False
        st.error("Your subscription no longer appears to be active: " + msg)
        st.stop()

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("SustainPro.ai is thinking..."):
            try:
                history = [
                    {"role": "system", "content": (
                        "You are SustainPro.ai, an expert sustainability and ESG advisor. "
                        "You provide practical, actionable guidance on decarbonization, "
                        "GHG accounting, ESG reporting, and climate strategy. "
                        "Be specific, concise, and business-focused."
                    )}
                ]
                for m in st.session_state.messages:
                    history.append({"role": m["role"], "content": m["content"]})

                response = client.responses.create(
                    model=OPENAI_MODEL,
                    input=history,
                )

                # Extract text from Responses API
                try:
                    content_block = response.output[0].content[0]
                    assistant_reply = getattr(content_block, "text", None) or getattr(content_block, "content", "")
                    if isinstance(assistant_reply, dict) and "value" in assistant_reply:
                        assistant_reply = assistant_reply["value"]
                except Exception:
                    # Fallback: string representation
                    assistant_reply = str(response)

            except Exception as e:
                assistant_reply = f"Error from OpenAI API: {e}"

            st.markdown(assistant_reply)
            st.session_state.messages.append({"role": "assistant", "content": assistant_reply})
