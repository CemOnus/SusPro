
# SustainPro.ai – Streamlit + Gumroad‑Gated OpenAI Frontend

This repository contains a ready‑to‑deploy Streamlit app that:

- Shows a public landing/chat page for **SustainPro.ai**  
- Uses **Gumroad** to handle payments & subscriptions  
- Verifies a user's **Gumroad license key** before granting access  
- When access is granted, gives the user a chat UI powered by the **OpenAI API**

You can host this on **Streamlit Cloud**, Render, or any other Python hosting provider.

---

## 1. Prerequisites

- Python 3.10+
- A Gumroad product configured as a **subscription** with:
  - A public product URL like `https://gumroad.com/l/YOURPERMALINK`
  - License keys enabled
- An OpenAI API key with access to your desired model (e.g. `gpt-4.1-mini`).

---

## 2. Local setup

```bash
git clone https://github.com/your-org/sustainpro-streamlit-gumroad.git
cd sustainpro-streamlit-gumroad
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-your-key-here
# Optional: override with any text model you prefer
OPENAI_MODEL=gpt-4.1-mini

# From your Gumroad product URL: https://gumroad.com/l/<THIS_PART>
GUMROAD_PRODUCT_PERMALINK=your_product_permalink_here
```

Then run the app:

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## 3. How the Gumroad gating works

1. In the **sidebar**, users click **“Go to Gumroad Checkout”** to buy/manage the subscription.
2. After purchase, Gumroad emails them a **license key**.
3. The user pastes the license key into the app and clicks **“Verify license”**.
4. The app calls the Gumroad `/v2/licenses/verify` endpoint for the product permalink.
5. If the license is valid and the subscription is still active:
   - `license_valid = True`
   - The chat UI is unlocked.
6. On **every** user message, the license is re‑checked so that if the subscription is cancelled or ends, access is revoked.

You remain fully in control via Gumroad:
- Cancel a subscription → future requests will fail the license check.
- Refund or chargeback → license is rejected.
- Lifetime product instead of subscription → the same flow works; the script just won’t find an ended subscription.

---

## 4. Deploying to Streamlit Cloud

1. Push this code to a GitHub repo (e.g. `sustainpro-streamlit-gumroad`).
2. In Streamlit Cloud:
   - Click **New app → From GitHub**.
   - Select your repo and `app.py` as the entrypoint.
3. In the **Secrets** section of your Streamlit app, add:

   ```env
   OPENAI_API_KEY=sk-your-key-here
   OPENAI_MODEL=gpt-4.1-mini
   GUMROAD_PRODUCT_PERMALINK=your_product_permalink_here
   ```

4. Deploy. The URL it gives you is your **SustainPro.ai frontend link**.

---

## 5. Customizing the GPT behavior

Inside `app.py`, look for the `history` list where the **system** message is set:

```python
history = [
    {"role": "system", "content": (
        "You are SustainPro.ai, an expert sustainability and ESG advisor. "
        "You provide practical, actionable guidance on decarbonization, "
        "GHG accounting, ESG reporting, and climate strategy. "
        "Be specific, concise, and business-focused."
    )}
]
```

Edit this text to match exactly how you want SustainPro.ai to behave.

If you want to align this with a custom GPT you built in ChatGPT, copy/paste those instructions into this system message.

---

## 6. Security notes

- Do **not** hard‑code your OpenAI API key in the source; always use environment variables or Streamlit secrets.
- The Gumroad endpoint used here (`/v2/licenses/verify`) does not require your Gumroad API key, only the product permalink + license key.
- For advanced usage (e.g. webhooks to track cancellations in your own DB), you can extend this project with your own backend.

---

## 7. Files

- `app.py` – the main Streamlit app (Gumroad gating + OpenAI chat)
- `requirements.txt` – Python dependencies
- `README.md` – this documentation

---

Happy shipping 🚀  
**SustainPro.ai** – now with built‑in subscription gating via Gumroad.
