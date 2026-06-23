import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
import streamlit as st
import plotly.express as px

# --- 1. SETUP DATA & MODEL (DIGITAL TWIN) ---
X_train = np.array([[5, 10], [10, 20], [15, 5], [20, 25], [25, 15]])
y_train = np.array([50, 80, 110, 90, 150])
model = LinearRegression().fit(X_train, y_train)

# Baseline
baseline_input = np.array([[10, 10]])
baseline_pred = model.predict(baseline_input)[0]

def run_simulation(new_iklan, new_diskon):
    intervention_input = np.array([[new_iklan, new_diskon]])
    return model.predict(intervention_input)[0]


st.set_page_config(page_title="Simulator Bisnis", page_icon="💼", layout="wide")


st.markdown("""
<style>
    div[data-testid="metric-container"] {
        background-color: #1f1f2e;
        border: 1px solid #3a3a52;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.4);
        transition: transform 0.3s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        border: 1px solid #00f2fe;
    }
</style>
""", unsafe_allow_html=True)

st.title("💼 Dashboard Executive: Simulator Kebijakan Toko")
st.markdown("---")

# --- 3. SIDEBAR: TUAS KEBIJAKAN & LINGKUNGAN ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/8653/8653130.png", width=100) # Logo Ilustrasi
    st.header("🎛️ Control Panel")
    
    st.subheader("Tuas Intervensi")
    iklan_slider = st.slider("Anggaran Iklan (Juta)", 0, 50, 10)
    diskon_slider = st.slider("Besaran Diskon (%)", 0, 50, 10)

    st.markdown("---")
    st.subheader("🌍 Faktor Eksternal")
    kondisi_pasar = st.radio(
        "Skenario Kondisi Pasar:",
        ["Normal", "Resesi (Daya Beli Turun)", "Booming (Daya Beli Naik)"]
    )

# --- 4. LOGIKA SIMULASI & MULTIPLIER ---
hasil_pred_base = run_simulation(iklan_slider, diskon_slider)

multiplier = 1.0
if kondisi_pasar == "Resesi (Daya Beli Turun)":
    multiplier = 0.8
elif kondisi_pasar == "Booming (Daya Beli Naik)":
    multiplier = 1.2

hasil_pred_final = hasil_pred_base * multiplier
delta = hasil_pred_final - baseline_pred

# --- 5. TAMPILAN HASIL (UI METRIC) ---
col1, col2 = st.columns(2)
col1.metric("📊 Target (Baseline Saat Ini)", f"Rp {baseline_pred:.2f} Jt")
col2.metric("🎯 Prediksi Skenario Baru", f"Rp {hasil_pred_final:.2f} Jt", f"{delta:.2f} Jt")

st.markdown("<br>", unsafe_allow_html=True)

# --- 6. VISUALISASI INTERAKTIF DENGAN PLOTLY ---
col_chart, col_text = st.columns([2, 1]) # Membagi layar jadi 2 kolom (Kiri lebih besar)

with col_chart:
    st.subheader("📈 Visualisasi Perbandingan")
    df = pd.DataFrame({
        'Skenario': ['Kondisi Saat Ini', 'Simulasi Kebijakan'],
        'Keuntungan (Juta)': [baseline_pred, hasil_pred_final],
        'Warna': ['Baseline', 'Intervensi']
    })
    
    # Membuat grafik batang yang modern dan interaktif
    fig = px.bar(df, x='Skenario', y='Keuntungan (Juta)', color='Warna',
                 text='Keuntungan (Juta)', 
                 color_discrete_map={'Baseline': '#FF4B4B', 'Intervensi': '#00F2FE'})
    
    fig.update_traces(texttemplate='<b>Rp %{text:.1f} Jt</b>', textposition='outside',
                      marker_line_color='rgb(8,48,107)', marker_line_width=1.5)
    fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', 
                      showlegend=False, yaxis_title="Keuntungan (Juta Rupiah)")
    
    st.plotly_chart(fig, use_container_width=True)

with col_text:
    st.subheader("💡 AI Analyst Report")
    st.write("Berdasarkan pergerakan tuas kebijakan dan kondisi pasar di samping, mesin memberikan rekomendasi berikut:")
    
    if delta > 15:
        st.success(f"**SANGAT DIREKOMENDASIKAN!**\n\nKebijakan ini diprediksi menaikkan keuntungan secara eksponensial (Naik Rp {delta:.2f} Juta). Lanjutkan eksekusi!")
    elif 0 <= delta <= 15:
        st.info(f"**AMAN (STABIL).**\n\nKebijakan membawa kenaikan positif (Naik Rp {delta:.2f} Juta). Namun, masih ada ruang untuk optimasi.")
    else:
        st.error(f"**PERINGATAN RISIKO TINGGI!**\n\nSkenario ini diprediksi merugikan toko sebesar Rp {abs(delta):.2f} Juta. Segera ubah parameter diskon atau anggaran iklan Anda.")