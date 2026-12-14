import streamlit as st
import pandas as pd
import joblib
import os

model = joblib.load('model_keterlambatan.pkl')

st.title("Sistem Monitoring & Prediksi Keterlambatan Bongkar Muat")

st.header("1. Input Data Operasional Kapal")
with st.form("form_bongkar_muat"):
    nama_kapal = st.text_input("Nama Kapal", placeholder="Contoh: KM Nusantara 01")
    jumlah_crane = st.number_input("Jumlah Crane Aktif", min_value=1, max_value=10, value=2)
    tonase_kargo = st.number_input("Total Tonase Kargo (Ton)", min_value=100, value=5000)
    cuaca = st.selectbox("Kondisi Cuaca", ["Cerah", "Hujan"])
    jumlah_buruh = st.number_input("Jumlah Tenaga Kerja / Buruh", min_value=5, max_value=100, value=20)
    
    submit = st.form_submit_button("Simpan & Prediksi Keterlambatan")

if submit:
    cuaca_angka = 1 if cuaca == "Hujan" else 0
    hasil_prediksi = model.predict([[jumlah_crane, tonase_kargo, cuaca_angka, jumlah_buruh]])[0]
    status_teks = "BERPOTENSI TERLAMBAT" if hasil_prediksi == 1 else "TEPAT WAKTU"
    
    if hasil_prediksi == 1:
        st.error(f"Peringatan: Kapal **{nama_kapal}** diprediksi **{status_teks}**!")
    else:
        st.success(f"Aman: Kapal **{nama_kapal}** diprediksi **{status_teks}**.")
        
    data_baru = pd.DataFrame([{
        "Nama Kapal": nama_kapal,
        "Jumlah Crane": jumlah_crane,
        "Tonase (Ton)": tonase_kargo,
        "Cuaca": cuaca,
        "Jumlah Buruh": jumlah_buruh,
        "Hasil Prediksi": status_teks
    }])
    
    file_log = "riwayat_bongkar_muat.csv"
    if os.path.exists(file_log):
        data_baru.to_csv(file_log, mode='a', header=False, index=False)
    else:
        data_baru.to_csv(file_log, index=False)

st.header("2. Riwayat Pencatatan Bongkar Muat")
if os.path.exists("riwayat_bongkar_muat.csv"):
    df_riwayat = pd.read_csv("riwayat_bongkar_muat.csv")
    st.dataframe(df_riwayat)
else:
    st.info("Belum ada data pencatatan.")
