import streamlit as st
import engine
import time

st.set_page_config(page_title="Layanan Tiket Timnas", page_icon="🦅", layout="wide")

st.markdown("""
<style>
    h1 {color: #D32F2F !important; font-weight: 800; text-transform: uppercase;}
    .stButton>button {background-color: #f0f2f6; color: #000; border-radius: 8px; font-weight: bold; border: 1px solid #ddd; padding: 10px 5px;}
    .stButton>button:hover {background-color: #D32F2F; color: white; border: 1px solid #D32F2F;}
    [data-testid="stSidebar"] {border-right: 4px solid #D32F2F;}
    .sidebar-btn>button {background-color: #D32F2F !important; color: white !important;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<h1 style='text-align: center;'>🦅 GARUDA ID</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'><strong>Pusat Bantuan Suporter</strong></p>", unsafe_allow_html=True)
    st.divider()
    
    st.markdown('<div class="sidebar-btn">', unsafe_allow_html=True)
    if st.button("🔄 Mulai Sesi Baru", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": engine.get_main_menu_text()}]
        engine.reset_session("user_streamlit_session")
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
        
    st.caption("© 2026 PSSI / Timnas Indonesia | Dev: aditya rizki")

st.title("🦅 Chatbot Tiket Timnas")
st.markdown("**#KitaGaruda 🇮🇩 | Layanan Resmi Pembelian & Kendala Tiket**")
st.divider()

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": engine.get_main_menu_text()}]

for i, message in enumerate(st.session_state.messages):
    avatar_icon = "🎫" if message["role"] == "user" else "🦅"
    with st.chat_message(message["role"], avatar=avatar_icon):
        st.markdown(message["content"])
        
        if message["role"] == "assistant" and "Selamat datang di Pusat Layanan" in message["content"] and i == len(st.session_state.messages) - 1:
            st.write("") 
            cols = st.columns(6)
            
            if cols[0].button("📅 Jadwal", use_container_width=True): st.session_state.clicked_btn = "Jadwal"
            if cols[1].button("💺 Harga", use_container_width=True): st.session_state.clicked_btn = "Harga"
            if cols[2].button("🎫 Beli Tiket", use_container_width=True): st.session_state.clicked_btn = "Beli tiket"
            if cols[3].button("🔍 Cek Status", use_container_width=True): st.session_state.clicked_btn = "Cek status"
            if cols[4].button("✏️ Ubah Tiket", use_container_width=True): st.session_state.clicked_btn = "Ubah tiket"
            if cols[5].button("🛠️ Bantuan", use_container_width=True): st.session_state.clicked_btn = "Bantuan"

if "clicked_btn" in st.session_state:
    user_input = st.session_state.clicked_btn
    del st.session_state.clicked_btn 
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.spinner("Garuda Bot sedang memproses..."):
        time.sleep(0.5) 
        response = engine.process_message("user_streamlit_session", user_input)
        st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

if user_input := st.chat_input("Ketik di sini"):
    with st.chat_message("user", avatar="🎫"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.spinner("Garuda Bot sedang mengetik..."):
        time.sleep(0.6) 
        response = engine.process_message("user_streamlit_session", user_input)
    
    with st.chat_message("assistant", avatar="🦅"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})