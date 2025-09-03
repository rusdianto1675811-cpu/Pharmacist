import streamlit as st
import google.generativeai as genai
import os

# ==============================================================================
# KONFIGURASI API KEY DENGAN STREAMLIT SECRETS (PENTING!)
# ==============================================================================
# Cara Penggunaan:
# 1. Buat file bernama `.streamlit/secrets.toml` di direktori yang sama.
# 2. Tambahkan baris ini di dalam file `secrets.toml`:
#    GEMINI_API_KEY = "AIzaSyBP8tq6LJYSu1_N99C0Brk2uKvDZhvlN5k"
# 3. Ganti "AIza..." dengan API Key Gemini Anda yang sesungguhnya.
# 4. Streamlit akan secara otomatis mengenali dan menyembunyikan API key ini saat di-deploy.
if "GEMINI_API_KEY" not in st.secrets:
    st.warning("API Key Gemini tidak ditemukan. Silakan tambahkan 'GEMINI_API_KEY' ke file secrets Anda.")
    st.stop()
API_KEY = st.secrets["GEMINI_API_KEY"]

# ==============================================================================
# PENGATURAN MODEL DAN JUDUL
# ==============================================================================
st.title("👨‍⚕️ Chatbot Apoteker")
MODEL_NAME = 'gemini-1.5-flash'
genai.configure(api_key=API_KEY)

# ==============================================================================
# KONTEKS AWAL CHATBOT
# ==============================================================================
INITIAL_CHATBOT_CONTEXT = [
    {
        "role": "user",
        "parts": ["Kamu adalah ahli apoteker. Tuliskan obat apa yang diinginkan untuk menyembuhkan penyakit anda Beri 2 kejadian menarik di tanggal yang diminta (DD/MM). Abaikan tahun. Jawaban singkat dan faktual. Tolak pertanyaan non-obat."]
    },
    {
        "role": "model",
        "parts": ["Baik! Berikan tanggal (DD/MM) untuk saya ceritakan tentang obat."]
    }
]

# ==============================================================================
# MANAJEMEN SESI CHAT DAN INTERFACE STREAMLIT
# ==============================================================================

# Inisialisasi riwayat chat di session_state
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.extend(INITIAL_CHATBOT_CONTEXT)

# Tampilkan pesan dari riwayat chat
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["parts"][0])

# Inisialisasi model dan sesi chat
try:
    model = genai.GenerativeModel(
        MODEL_NAME,
        generation_config=genai.types.GenerationConfig(
            temperature=0.4,
            max_output_tokens=500
        )
    )
    # Re-initialisasi chat session setiap kali prompt baru
    chat = model.start_chat(history=st.session_state.messages)
except Exception as e:
    st.error(f"Kesalahan saat inisialisasi model: {e}")
    st.stop()

# Menangani input pengguna
if prompt := st.chat_input("Tulis pesan di sini..."):
    # Tampilkan pesan pengguna di antarmuka
    st.session_state.messages.append({"role": "user", "parts": [prompt]})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("model"):
        with st.spinner("Sedang mengetik..."):
            try:
                response = chat.send_message(prompt, request_options={"timeout": 60})
                if response and response.text:
                    st.markdown(response.text)
                    st.session_state.messages.append({"role": "model", "parts": [response.text]})
                else:
                    st.error("Maaf, saya tidak bisa memberikan balasan. Respons API kosong atau tidak valid.")
            except Exception as e:
                st.error(f"Maaf, terjadi kesalahan saat berkomunikasi dengan Gemini: {e}")
