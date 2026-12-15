import streamlit as st
import json
import re
from PIL import Image
import io

st.set_page_config(page_title="MediExplain AI", page_icon="🩺", layout="wide", initial_sidebar_state="collapsed")

# Get API key ONLY from Secrets - never hardcode it
try:
    API_KEY = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    API_KEY = ""
import os
if not API_KEY:
    API_KEY = os.environ.get("GEMINI_API_KEY", "")

st.markdown("""
<style>
#MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stAppDeployButton"], [data-testid="stHeader"], .stAppDeployButton, [data-testid="stStatusWidget"] {visibility: hidden !important; display: none !important; height: 0 !important;}
button[kind="header"] { display: none !important; }
.stApp { background: #F1F5F9 !important; }
[data-testid="stAppViewContainer"] { background: #F1F5F9 !important; padding-top: 16px !important; }
.block-container { max-width: 1280px !important; padding-top: 8px !important; padding-bottom: 20px !important; }
.header { background: #FFFFFF; padding: 14px 22px; border-radius: 18px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 4px 20px rgba(15,23,42,0.06); border: 1px solid #E2E8F0; margin-bottom: 20px; }
.logo { color: #2563EB; font-size: 26px; font-weight: 800; }
[data-testid="column"] { background: #FFFFFF !important; border-radius: 18px !important; padding: 26px !important; box-shadow: 0 4px 20px rgba(15,23,42,0.06) !important; border: 1px solid #E2E8F0 !important; }
h2 { color: #0F172A !important; font-size: 26px !important; font-weight: 750 !important; }
p, div, span, label { color: #1E293B; }
[data-testid="stFileUploader"] section { background: #F8FAFC !important; border: 1px solid #E2E8F0 !important; border-radius: 12px !important; }
[data-testid="stFileUploader"] button { background: #0F172A !important; color: white !important; border-radius: 8px !important; }
.stButton > button { border-radius: 12px !important; font-weight: 700 !important; height: 48px !important; font-size: 15px !important; border: none !important; background: #10B981 !important; color: white !important; }
.empty-box { background: #F8FAFC; border-radius: 14px; padding: 28px 16px; text-align: center; border: 1px dashed #CBD5E1; }
.result-card { border-radius: 14px; padding: 16px; margin-bottom: 12px; display: flex; gap: 12px; align-items: flex-start; }
.result-low { background: #FEF2F2; border: 1px solid #FECACA; }
.result-high { background: #FFF7ED; border: 1px solid #FDBA74; }
.result-normal { background: #F0FDF4; border: 1px solid #BBF7D0; }
.badge { padding: 3px 9px; border-radius: 20px; font-size: 12px; font-weight: 700; }
.badge-low { background: #FEE2E2; color: #DC2626; }
.badge-normal { background: #D1FAE5; color: #059669; }
.diet-card { background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 14px; padding: 16px; margin-top: 14px; }
.disclaimer { background: #FFFBEB; border: 1px solid #FDE68A; border-radius: 12px; padding: 13px 16px; color: #92400E; font-size: 14px; margin-bottom: 16px; text-align: center; }
.disclaimer b { color: #92400E !important; }
.bottom-card { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 18px; padding: 24px; box-shadow: 0 4px 20px rgba(15,23,42,0.06); margin-top: 20px; }
.step-box { background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 18px; text-align: center; }
.step-num { width: 44px; height: 44px; border-radius: 50%; background: #2563EB; color: white !important; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 18px; margin: 0 auto 10px auto; }
.chip { display: inline-block; background: #EFF6FF; color: #1E40AF !important; border: 1px solid #BFDBFE; padding: 6px 12px; border-radius: 20px; font-size: 13px; font-weight: 600; margin: 4px; }
.tip-card { background: #FFFBEB; border: 1px solid #FDE68A; border-radius: 14px; padding: 16px; }

/* ANIMATIONS */
@keyframes fadeUp { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
@keyframes pulseBtn { 0% { box-shadow: 0 0 0 0 rgba(16,185,129,0.45); } 70% { box-shadow: 0 0 0 10px rgba(16,185,129,0); } 100% { box-shadow: 0 0 0 0 rgba(16,185,129,0); } }
@keyframes floatIcon { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
@keyframes shimmer { 0% { background-position: -200px 0; } 100% { background-position: 200px 0; } }
.header { animation: fadeUp 0.6s ease; }
[data-testid="column"] { animation: fadeUp 0.7s ease; }
.result-card { animation: fadeUp 0.5s ease; }
.stButton > button { animation: pulseBtn 2s infinite; }
.step-box:hover { transform: translateY(-4px); transition: 0.3s; box-shadow: 0 8px 24px rgba(37,99,235,0.12); }
.chip { transition: 0.2s; }
.chip:hover { background: #DBEAFE; transform: scale(1.05); }
.empty-box div:first-child { animation: floatIcon 2.5s ease-in-out infinite; }


[data-testid="stFileUploader"] button, [data-testid="stFileUploader"] button * { color: white !important; background: #0F172A !important; }
[data-testid="stFileUploader"] small, [data-testid="stFileUploader"] span, [data-testid="stFileUploader"] p { color: #64748B !important; }
[data-testid="stFileUploader"] section > div > span { color: #64748B !important; }


[data-testid="stAlert"] { color: #0F172A !important; background: #FEF2F2 !important; }
[data-testid="stAlert"] * { color: #0F172A !important; }
[data-testid="stSuccess"] { color: #065F46 !important; background: #ECFDF5 !important; }
[data-testid="stSuccess"] * { color: #065F46 !important; }

</style>
""", unsafe_allow_html=True)


# DISCLAIMER ON TOP
st.markdown("""<div class="disclaimer">⚠️ <b>Disclaimer:</b> This is not a doctor. For understanding only. Final decision is your doctor's. In emergency, go to hospital immediately.</div>""", unsafe_allow_html=True)
st.markdown("""<div class="header"><div class="logo">✚ MediExplain AI</div><div style="background:#ECFDF5;color:#059669;padding:8px 14px;border-radius:20px;font-size:13px;font-weight:700;">● AI Powered • No Login Needed</div></div>""", unsafe_allow_html=True)

if "result" not in st.session_state: st.session_state.result = None
if "summary" not in st.session_state: st.session_state.summary = ""

col1, col2 = st.columns([1, 1], gap="large")
with col1:
    st.markdown("## Upload Medical Report")
    st.caption("Upload a clear photo of your report. AI will read it automatically.")
    st.markdown("<div style='font-weight:700;margin:14px 0 8px 0;'>Upload Medical Report Photo</div>", unsafe_allow_html=True)
    up = st.file_uploader("Upload Medical Report Photo", type=["png","jpg","jpeg","pdf"], label_visibility="collapsed")
    if up is not None:
        st.success(f"Uploaded: {up.name}")
        try:
            if up.type.startswith("image"):
                img = Image.open(up)
                st.image(img, caption="Your Report", width=360)
        except Exception:
            pass
        # ANALYZE BUTTON - This is the only button needed
        if st.button("Analyze My Report", use_container_width=True):
            if not API_KEY:
                st.error("API key not found. Please add GEMINI_API_KEY in .streamlit/secrets.toml or Streamlit Cloud Secrets.")
            else:
                with st.spinner("AI is reading your report. Please wait..."):
                    try:
                        from google import genai
                        client = genai.Client(api_key=API_KEY)
                        up.seek(0)
                        img_bytes = up.read()
                        pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
                        # FAST FIX: Resize big photos - small photo = fast + correct reading
                        max_size = 1024
                        if max(pil_img.size) > max_size:
                            ratio = max_size / max(pil_img.size)
                            pil_img = pil_img.resize((int(pil_img.width*ratio), int(pil_img.height*ratio)))
                        prompt = """You are a medical report explainer. Read this medical report photo carefully.
Extract ALL tests you can see. For each test, return: test name, value, unit, normal_low, normal_high, status (LOW, HIGH, NORMAL), and a simple explanation in easy English (1-2 lines, no medical jargon).
Also return: summary (2-3 lines overall), diet_tips (list of 3-5 simple diet tips).
Return ONLY valid JSON in this format, no other text:
{"tests": [{"test": "Hemoglobin", "value": 12.3, "unit": "g/dL", "normal_low": 13.0, "normal_high": 17.0, "status": "LOW", "explanation": "Low Hemoglobin means anemia. You may feel tired."}], "summary": "Overall summary here.", "diet_tips": ["Tip 1", "Tip 2"]}
If you cannot read a value, skip that test. Do not guess values. Use only English."""
                        response = None
                        last_err = None
                        # AUTO-DISCOVERY: Ask Google what models are available - no more guessing names
                        model_names = []
                        try:
                            for m in client.models.list():
                                name = getattr(m, "name", "") or ""
                                # name is like models/gemini-xxx - take short name
                                short = name.replace("models/", "")
                                actions = getattr(m, "supported_actions", None) or getattr(m, "supported_generation_methods", None) or []
                                if "generateContent" in actions or not actions:
                                    model_names.append(short)
                        except Exception as e:
                            last_err = e
                        # Prefer fast flash-lite / flash models first
                        def _rank(n):
                            n2 = n.lower()
                            if "flash-lite" in n2: return 0
                            if "flash" in n2: return 1
                            if "pro" in n2: return 2
                            return 3
                        model_names = sorted(set(model_names), key=_rank)
                        if not model_names:
                            model_names = ["gemini-3.5-flash-lite", "gemini-2.0-flash", "gemini-flash-latest"]
                        for model_name in model_names:
                            try:
                                response = client.models.generate_content(model=model_name, contents=[prompt, pil_img])
                                break
                            except Exception as e:
                                last_err = e
                                continue
                        if response is None:
                            raise last_err if last_err else Exception("No Gemini model available")
                        text = response.text.strip()
                        # Extract JSON from response
                        m = re.search(r"\{.*\}", text, re.DOTALL)
                        if m:
                            text = m.group(0)
                        data = json.loads(text)
                        st.session_state.result = data
                        st.session_state.summary = data.get("summary", "")
                        st.rerun()
                    except Exception as e:
                        st.error(f"AI could not read this photo. Please try a clearer photo. Error: {e}")
    if st.button("Clear", use_container_width=True):
        st.session_state.result = None
        st.session_state.summary = ""
        st.rerun()

with col2:
    st.markdown("""<div style="display:flex;align-items:center;gap:10px;"><h2 style="margin:0;">AI Analysis Result</h2><span style="background:#6366F1;color:white;padding:4px 9px;border-radius:7px;font-size:12px;font-weight:700;">AI-Powered</span></div>""", unsafe_allow_html=True)
    data = st.session_state.result
    if data is None:
        if up is None:
            st.markdown("""<div class="empty-box"><div style="font-size:30px;">📤</div><div style="font-weight:700;margin-top:8px;color:#0F172A;">No report uploaded yet</div><div style="font-size:13.5px;color:#64748B;line-height:1.6;">Upload your medical report photo on the left side.<br>Then click Analyze My Report.</div></div>""", unsafe_allow_html=True)
        else:
            st.markdown("""<div class="empty-box"><div style="font-size:30px;">📄</div><div style="font-weight:700;margin-top:8px;color:#0F172A;">Photo uploaded.</div><div style="font-size:13.5px;color:#64748B;">Click Analyze My Report on the left side to get AI analysis.</div></div>""", unsafe_allow_html=True)
    else:
        tests = data.get("tests", [])
        if tests:
            for item in tests:
                label = item.get("test", "Test")
                val = item.get("value", "")
                unit = item.get("unit", "")
                status = str(item.get("status", "NORMAL")).upper()
                desc = item.get("explanation", "")
                if status == "LOW":
                    st.markdown(f"""<div class="result-card result-low"><div style="width:42px;height:42px;border-radius:50%;background:#FEE2E2;display:flex;align-items:center;justify-content:center;font-size:19px;flex-shrink:0;">↓</div><div><div style="font-weight:750;color:#0F172A;">{label} - {val} {unit} <span class="badge badge-low">Low</span></div><div style="font-size:14px;color:#475569;margin-top:5px;line-height:1.5;">{desc}</div></div></div>""", unsafe_allow_html=True)
                elif status == "HIGH":
                    st.markdown(f"""<div class="result-card result-high"><div style="width:42px;height:42px;border-radius:50%;background:#FFEDD5;display:flex;align-items:center;justify-content:center;font-size:19px;flex-shrink:0;">⚡</div><div><div style="font-weight:750;color:#0F172A;">{label} - {val} {unit} <span class="badge" style="background:#FFEDD5;color:#EA580C;">High</span></div><div style="font-size:14px;color:#475569;margin-top:5px;line-height:1.5;">{desc}</div></div></div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"""<div class="result-card result-normal"><div style="width:42px;height:42px;border-radius:50%;background:#D1FAE5;display:flex;align-items:center;justify-content:center;font-size:19px;flex-shrink:0;">✓</div><div><div style="font-weight:750;color:#0F172A;">{label} - {val} {unit} <span class="badge badge-normal">Normal</span></div><div style="font-size:14px;color:#475569;margin-top:5px;line-height:1.5;">{desc}</div></div></div>""", unsafe_allow_html=True)
            st.markdown(f"""<div style="background:#EFF6FF;border:1px solid #BFDBFE;border-radius:12px;padding:16px;margin-top:10px;"><div style="font-weight:750;">Summary</div><div style="font-size:14px;color:#475569;margin-top:6px;line-height:1.6;">{data.get("summary","")}</div></div>""", unsafe_allow_html=True)
            tips = data.get("diet_tips", [])
            if tips:
                st.markdown('<div class="diet-card">', unsafe_allow_html=True)
                st.markdown('<div style="font-weight:750;margin-bottom:10px;color:#0F172A;">🌿 Diet Suggestions</div>', unsafe_allow_html=True)
                for tip in tips:
                    st.markdown(f'<div style="display:flex;gap:8px;margin-bottom:8px;font-size:14px;"><span style="color:#10B981;font-weight:700;">✓</span><span>{tip}</span></div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("AI could not find any tests in this photo. Please upload a clearer photo.")

# Bottom sections
st.markdown("""<div class="bottom-card"><h2 style="margin:0 0 6px 0;">How It Works</h2><p style="color:#64748B;margin:0;">3 simple steps. No typing. No confusion.</p></div>""", unsafe_allow_html=True)
s1, s2, s3 = st.columns(3, gap="medium")
with s1:
    st.markdown("""<div class="step-box"><div class="step-num">1</div><div style="font-weight:750;font-size:16px;">Upload Photo</div><div style="color:#64748B;font-size:14px;margin-top:6px;line-height:1.5;">Take a clear photo of your medical report and upload it here.</div></div>""", unsafe_allow_html=True)
with s2:
    st.markdown("""<div class="step-box"><div class="step-num" style="background:#10B981;">2</div><div style="font-weight:750;font-size:16px;">Click Analyze</div><div style="color:#64748B;font-size:14px;margin-top:6px;line-height:1.5;">AI reads all tests and values automatically. No selection, no typing.</div></div>""", unsafe_allow_html=True)
with s3:
    st.markdown("""<div class="step-box"><div class="step-num" style="background:#7C3AED;">3</div><div style="font-weight:750;font-size:16px;">Understand</div><div style="color:#64748B;font-size:14px;margin-top:6px;line-height:1.5;">Get simple English explanation and diet tips.</div></div>""", unsafe_allow_html=True)

b1, b2 = st.columns([2, 1], gap="medium")
with b1:
    st.markdown("""<div class="bottom-card"><h2 style="margin:0 0 10px 0;">Supported Tests - 78 Tests</h2><div><span class="chip">🩸 Hemoglobin</span><span class="chip">☀️ Vitamin D</span><span class="chip">💊 Vitamin B12</span><span class="chip">🍬 Blood Sugar</span><span class="chip">📊 HbA1c</span><span class="chip">❤️ Cholesterol</span><span class="chip">🦋 Thyroid - TSH</span><span class="chip">🛡️ WBC</span><span class="chip">🩸 Platelets</span><span class="chip">🫘 Creatinine - Kidney</span><span class="chip">🫁 SGPT - Liver</span><span class="chip">🔴 RBC Count</span></div><p style="color:#64748B;font-size:13px;margin-top:12px;">All 78 tests are included: Blood, Diabetes, Thyroid, Liver, Kidney, Heart, Urine, Eye, Ear, Nose, Mouth, Skin and more. AI will detect them automatically.</p></div>""", unsafe_allow_html=True)
with b2:
    st.markdown("""<div class="bottom-card"><h2 style="margin:0 0 10px 0;">💡 Good To Know</h2><div class="tip-card"><div style="font-weight:700;color:#92400E;">Take a clear photo</div><div style="color:#78350F;font-size:14px;margin-top:6px;line-height:1.5;">Keep the report flat, in good light, with all numbers visible. Blurry photos give wrong results.</div></div><div style="margin-top:12px;font-size:14px;color:#475569;line-height:1.6;">✓ Your photo is not saved<br>✓ No login needed<br>✓ Works on phone and laptop</div></div>""", unsafe_allow_html=True)
st.markdown("""<div style="text-align:center;color:#94A3B8;font-size:13px;margin-top:20px;">MediExplain AI • For understanding only • Always consult your doctor</div>""", unsafe_allow_html=True)
