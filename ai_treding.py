import streamlit as st
import google.generativeai as genai
from PIL import Image

# ==========================================
# 1. SETUP & MODEL
# ==========================================
API_KEY = "AIzaSyBUqdDMRdMJBt6ytGoh2NdmyiIsoYwBWYc"
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

st.set_page_config(page_title="AI Market Agent Pro", layout="wide")

# ==========================================
# 2. SIDEBAR: KALKULATOR RISIKO
# ==========================================
with st.sidebar:
    st.header("🧮 Risk Management")
    saldo = st.number_input("Saldo Modal ($)", min_value=0.0, value=1000.0)
    resiko = st.slider("Resiko per Trade (%)", 0.5, 5.0, 1.0, step=0.5)
    
    st.divider()
    harga_entry = st.number_input("Harga Entry", min_value=0.0, format="%.5f")
    harga_sl = st.number_input("Harga Stop Loss (SL)", min_value=0.0, format="%.5f")
    
    if st.button("Hitung Ukuran Posisi"):
        if harga_entry > 0 and harga_sl > 0 and harga_entry != harga_sl:
            jarak_sl = abs(harga_entry - harga_sl)
            nominal_resiko = saldo * (resiko / 100)
            lot_unit = nominal_resiko / jarak_sl
            st.success(f"Maksimal Rugi: ${nominal_resiko:.2f}")
            st.info(f"Ukuran Posisi: {lot_unit:.4f} Unit")

# ==========================================
# 3. KONTEN UTAMA: AI VISION & CHAT
# ==========================================
st.title("🤖 AI Market Agent")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_image" not in st.session_state:
    st.session_state.last_image = None

upload_file = st.file_uploader("Upload Chart", type=["jpg", "png", "jpeg"])

if upload_file:
    img = Image.open(upload_file)
    st.session_state.last_image = img
    st.image(img, caption="Chart Anda", use_container_width=True)

    if st.button("🔍 Analisa Sekarang"):
        prompt_awal = "Analisa tren, support/resistance, dan berikan saran Buy/Sell dari gambar ini."
        with st.spinner("Menganalisa..."):
            response = model.generate_content([prompt_awal, img])
            st.session_state.messages.append({"role": "assistant", "content": response.text})

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if user_input := st.chat_input("Tanya detail..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"): st.markdown(user_input)
    with st.chat_message("assistant"):
        res = model.generate_content([user_input, st.session_state.last_image]) if st.session_state.last_image else model.generate_content(user_input)
        st.markdown(res.text)
        st.session_state.messages.append({"role": "assistant", "content": res.text})
