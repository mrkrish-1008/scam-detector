import streamlit as st
from groq import Groq
from google import genai
from PIL import Image

# 1. Page Configuration
st.set_page_config(
    page_title="SCAM DETECTOR",
    page_icon="🛡️",
    layout="centered"
)

# 2. Custom CSS for a Sleek, Modern, Frustration-Free UI
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    .hero-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 28px 22px;
        border-radius: 16px;
        border: 1px solid #334155;
        text-align: center;
        margin-bottom: 22px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }
    .hero-title {
        color: #f8fafc;
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin: 0;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 1rem;
        margin-top: 8px;
    }
    .verdict-danger {
        background-color: rgba(239, 68, 68, 0.15);
        border-left: 6px solid #ef4444;
        padding: 16px;
        border-radius: 10px;
        color: #fca5a5;
        font-weight: 700;
        font-size: 1.15rem;
        margin-bottom: 16px;
    }
    .verdict-warning {
        background-color: rgba(245, 158, 11, 0.15);
        border-left: 6px solid #f59e0b;
        padding: 16px;
        border-radius: 10px;
        color: #fcd34d;
        font-weight: 700;
        font-size: 1.15rem;
        margin-bottom: 16px;
    }
    .verdict-safe {
        background-color: rgba(16, 185, 129, 0.15);
        border-left: 6px solid #10b981;
        padding: 16px;
        border-radius: 10px;
        color: #6ee7b7;
        font-weight: 700;
        font-size: 1.15rem;
        margin-bottom: 16px;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Hero Banner Header
st.markdown("""
    <div class="hero-box">
        <div class="hero-title">🛡️ SCAM DETECTOR</div>
        <div class="hero-sub">Instant AI Protection Against Fake Links, Fraud SMS, Job Scams & Phishing</div>
    </div>
""", unsafe_allow_html=True)

# 4. Initialize AI Clients Safely
groq_client = Groq(api_key=st.secrets["GROQ_API_KEY"])
gemini_client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

def analyze_content(prompt_text, image_obj=None):
    """Uses Gemini for images/text and Groq as ultra-fast primary text engine."""
    if image_obj is not None:
        for model_name in ["gemini-3.8-flash", "gemini-2.5-flash"]:
            try:
                res = gemini_client.models.generate_content(
                    model=model_name,
                    contents=[prompt_text, image_obj]
                )
                return res.text
            except Exception:
                continue
        return "ERROR: Image analysis server is temporarily busy. Please try again in 10 seconds."

    # Text Analysis: Try Groq first for instant response
    try:
        models = [
            m.id for m in groq_client.models.list().data
            if "whisper" not in m.id and "guard" not in m.id and "tts" not in m.id
        ]
        active_model = models[0] if models else "llama-3.1-8b-instant"
        chat = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt_text}],
            model=active_model
        )
        return chat.choices[0].message.content
    except Exception:
        try:
            res = gemini_client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt_text
            )
            return res.text
        except Exception as err:
            return f"ERROR: Servers temporarily busy. Please try again shortly. ({err})"

# 5. Settings Bar (Language + Quick Demo Samples)
col_lang, col_sample = st.columns([1, 1])
language = col_lang.selectbox("🌐 Report Language:", ["English", "Hindi", "Gujarati"])

sample_choice = col_sample.selectbox(
    "🧪 Try a Sample Message (Optional):",
    [
        "None (I will paste/upload my own)",
        "Fake Bank KYC SMS",
        "Part-Time WhatsApp Job Scam",
        "Genuine Bank Transaction Alert"
    ]
)

sample_texts = {
    "None (I will paste/upload my own)": "",
    "Fake Bank KYC SMS": "Dear Customer, your SBI YONO account will be BLOCKED today! Update your PAN card immediately at http://sbi-kyc-update99.in or lose access.",
    "Part-Time WhatsApp Job Scam": "Hello! Earn Rs. 3,500 to 8,000 daily working from home just by liking YouTube videos! No experience needed. Message our HR manager on Telegram @hr_earn_fast now!",
    "Genuine Bank Transaction Alert": "Rs. 450.00 debited from A/c XX4821 on 18-12-26 via UPI Ref No 635291048211. If not done by you, call 1800-258-6161 or visit your nearest branch."
}

# 6. Clean Tabs for Text vs. Screenshot Upload
tab1, tab2 = st.tabs(["📝 Paste Suspicious Text / Link", "📸 Upload Screenshot"])

with tab1:
    user_msg = st.text_area(
        "Paste the SMS, WhatsApp forward, email, or website link here:",
        value=sample_texts[sample_choice],
        height=130,
        placeholder="Example: 'Congratulations! You won ₹25,00,000 in KBC lottery. Click here to claim...'"
    )
    scan_text_btn = st.button("🔍 Scan Message Now", type="primary", use_container_width=True)

with tab2:
    uploaded_img = st.file_uploader(
        "Upload a screenshot of a suspicious message, payment request, or fake offer:",
        type=["png", "jpg", "jpeg"]
    )
    if uploaded_img:
        img = Image.open(uploaded_img)
        st.image(img, caption="Uploaded Screenshot", width="stretch")
    scan_img_btn = st.button("🔍 Scan Screenshot Now", type="primary", use_container_width=True)

# 7. Run Analysis & Display Structured Verdict Card
def display_result(raw_result):
    if raw_result.startswith("ERROR:"):
        st.error(raw_result)
        return

    upper_res = raw_result.upper()
    if "HIGH RISK" in upper_res or "SCAM" in upper_res[:120]:
        st.markdown('<div class="verdict-danger">🚨 VERDICT: HIGH RISK — LIKELY A SCAM! Do NOT click links or share OTPs.</div>', unsafe_allow_html=True)
    elif "SUSPICIOUS" in upper_res or "CAUTION" in upper_res[:120]:
        st.markdown('<div class="verdict-warning">⚠️ VERDICT: SUSPICIOUS — Proceed with extreme caution.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="verdict-safe">✅ VERDICT: APPEARS SAFE — No obvious scam triggers found.</div>', unsafe_allow_html=True)

    st.markdown(raw_result)

analysis_prompt = f"""
You are a senior Indian cybersecurity & anti-fraud analyst. Analyze the provided message or screenshot for scams, phishing, fake job offers, lottery fraud, KYC scams, or malicious links.
Write the entire response clearly in {language}.

Format your response strictly with these 4 clean sections:
1. **Risk Level:** Start with exactly one of these tags: [HIGH RISK], [SUSPICIOUS], or [SAFE], followed by a Risk Score out of 100 (e.g., 95/100).
2. **Red Flags Detected:** Bullet points explaining the exact psychological tricks, fake URLs, urgency tactics, or suspicious requests found.
3. **What Happens If You Reply/Click:** Briefly explain the real-world danger (e.g., bank account drain, malware, identity theft).
4. **Actionable Safety Steps:** 3 simple, clear steps the user should take right now (including reporting on cybercrime.gov.in or calling 1930 in India if scammed).
"""

if scan_text_btn:
    if user_msg.strip():
        with st.spinner("🛡️ Scanning for fraud patterns, fake URLs, and red flags..."):
            result = analyze_content(f"{analysis_prompt}\n\nMessage to analyze:\n{user_msg}")
            display_result(result)
    else:
        st.warning("Please paste a message or pick a sample from the dropdown above first!")

if scan_img_btn:
    if uploaded_img is not None:
        with st.spinner("🛡️ Scanning screenshot for visual scam triggers..."):
            result = analyze_content(analysis_prompt, image_obj=img)
            display_result(result)
    else:
        st.warning("Please upload a screenshot image first!")

# 8. Helpful Indian Cyber-Helpline Footer Card
st.divider()
st.info("🇮🇳 **India Cyber Fraud Helpline:** If you have already lost money or shared an OTP, immediately call **1930** or report at **[cybercrime.gov.in](https://cybercrime.gov.in)**.")
