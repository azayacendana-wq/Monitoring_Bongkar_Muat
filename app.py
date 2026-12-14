import streamlit as st
import pandas as pd
import joblib
import os

# Pengaturan halaman web
st.set_page_config(page_title="Monitoring Bongkar Muat", layout="centered")

# Muat model prediksi
model = joblib.load('model_keterlambatan.pkl')

# Judul & Keterangan Purwarupa TA
st.title("🚢 Sistem Monitoring & Prediksi Keterlambatan Bongkar Muat")
st.info("ℹ️ **Catatan Akademik:** Aplikasi ini merupakan purwarupa (*prototype*) simulasi untuk keperluan Tugas Akhir (TA) S1.")

# --- BAGIAN 1: FORM PENCATATAN & PREDIKSI ---
st.header("1. Input Data Operasional Kapal")
with st.form("form_bongkar_muat"):
    nama_kapal = st.text_input("Nama Kapal", placeholder="Contoh: KM Nusantara 01")
    col1, col2 = st.columns(2)
    with col1:
        jumlah_crane = st.number_input("Jumlah Crane Aktif", min_value=1, max_value=10, value=2)
        cuaca = st.selectbox("Kondisi Cuaca", ["Cerah", "Hujan"])
    with col2:
        tonase_kargo = st.number_input("Total Tonase Kargo (Ton)", min_value=100, value=5000)
        jumlah_buruh = st.number_input("Jumlah Tenaga Kerja / Buruh", min_value=5, max_value=100, value=20)
    
    submit = st.form_submit_button("Simpan & Prediksi Keterlambatan")

if submit:
    if nama_kapal.strip() == "":
        st.warning("⚠️ Mohon isi **Nama Kapal** terlebih dahulu sebelum memprediksi.")
    else:
        cuaca_angka = 1 if cuaca == "Hujan" else 0
        hasil_prediksi = model.predict([[jumlah_crane, tonase_kargo, cuaca_angka, jumlah_buruh]])[0]
        status_teks = "BERPOTENSI TERLAMBAT" if hasil_prediksi == 1 else "TEPAT WAKTU"
        
        if hasil_prediksi == 1:
            st.error(f"🚨 Peringatan: Kapal **{nama_kapal}** diprediksi **{status_teks}**!")
        else:
            st.success(f"✅ Aman: Kapal **{nama_kapal}** diprediksi **{status_teks}**.")
            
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

# --- BAGIAN 2: GRAFIK & TABEL MONITORING RIWAYAT ---
st.header("2. Dashboard & Riwayat Pencatatan")
if os.path.exists("riwayat_bongkar_muat.csv"):
    df_riwayat = pd.read_csv("riwayat_bongkar_muat.csv")
    
    # Menampilkan Grafik Ringkasan Status Prediksi
    st.subheader("📊 Grafik Perbandingan Status Keterlambatan")
    ringkasan_status = df_riwayat["Hasil Prediksi"].value_counts()
    st.bar_chart(ringkasan_status)
    
    # Menampilkan Tabel Data
    st.subheader("📋 Tabel Riwayat Operasional")
    st.dataframe(df_riwayat, use_container_width=True)
    
    # Tombol Unduh Laporan CSV (Bisa dibuka di Excel)
    csv_data = df_riwayat.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Unduh Laporan Riwayat (CSV / Excel)",
        data=csv_data,
        file_name="laporan_bongkar_muat.csv",
        mime="text/csv"
    )
else:
    st.info("Belum ada data pencatatan. Silakan masukkan data kapal pada formulir di atas untuk melihat grafik dan tabel.")
