import streamlit as st
import pandas as pd
from fpdf import FPDF
import datetime
import os

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Sistem Pengurusan PBD", layout="wide", page_icon="🏫")

# --- NAMA FAIL DATABASE ---
CSV_FILE = "pbd_database.csv"

# --- CSS TEMA ---
st.markdown("""
    <style>
    .main { background-color: #f4f6f9; }
    h1, h2, h3 { color: #003366; font-family: 'Arial', sans-serif; }
    .stButton>button { background-color: #003366; color: white; width: 100%; border-radius: 5px; }
    .stButton>button:hover { background-color: #ffcc00; color: black; border: 1px solid #003366; }
    div[data-testid="stMetricValue"] { font-size: 1.5rem; color: #003366; }
    </style>
    """, unsafe_allow_html=True)

# --- FUNGSI DATABASE (CSV) ---
def load_data():
    """Memuat naik data dari fail CSV. Jika tiada, cipta baru."""
    if os.path.exists(CSV_FILE):
        return pd.read_csv(CSV_FILE)
    else:
        # Struktur lajur database
        return pd.DataFrame(columns=["Nama Murid", "Kelas", "Subjek", "TP", "Tarikh", "Guru", "SK", "SP"])

def save_to_database(new_data):
    """Menambah data baru ke dalam fail CSV."""
    if not os.path.isfile(CSV_FILE):
        new_data.to_csv(CSV_FILE, index=False)
    else:
        new_data.to_csv(CSV_FILE, mode='a', header=False, index=False)

# --- FUNGSI JANA PDF ---
def generate_pdf(guru, subjek, kelas, sk, sp, tarikh, df_murid):
    pdf = FPDF()
    pdf.add_page()
    
    # Cuba cari logo
    if os.path.exists("logo.png"):
        try: pdf.image("logo.png", 10, 8, 25)
        except: pass

    # Header
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, txt="BORANG TRANSIT PBD", ln=True, align='C')
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, txt="Sekolah Kebangsaan LKTP Linggiu", ln=True, align='C')
    pdf.ln(20)
    
    # Info
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 8, txt=f"Guru: {guru} | Kelas: {kelas}", ln=True)
    pdf.cell(0, 8, txt=f"Subjek: {subjek} | Tarikh: {str(tarikh)}", ln=True)
    pdf.cell(0, 8, txt=f"SK: {sk}", ln=True)
    pdf.cell(0, 8, txt=f"SP: {sp}", ln=True)
    pdf.ln(10)
    
    # Jadual
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(15, 10, "No", 1)
    pdf.cell(100, 10, "Nama Murid", 1)
    pdf.cell(30, 10, "TP", 1, ln=True, align='C')
    
    pdf.set_font("Arial", size=10)
    for index, row in df_murid.iterrows():
        pdf.cell(15, 10, str(index + 1), 1)
        pdf.cell(100, 10, str(row['Nama Murid']), 1)
        pdf.cell(30, 10, str(row['TP']), 1, ln=True, align='C')
        
    return pdf.output(dest='S').encode('latin-1')

# --- LOGIN ---
if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.header("🔐 Log Masuk")
        user = st.text_input("ID")
        pwd = st.text_input("Password", type="password")
        if st.button("Masuk"):
            if user == "admin" and pwd == "cikgu123":
                st.session_state['logged_in'] = True
                st.rerun()
            else:
                st.error("Salah.")
else:
    # --- SISTEM UTAMA ---
    with st.sidebar:
        st.write("### Menu Utama")
        pilihan_menu = st.radio("Navigasi", ["1. Pengisian Data", "2. Lihat Rekod Terdahulu", "3. Analisis Akhir Tahun"])
        st.write("---")
        if st.button("Log Keluar"):
            st.session_state['logged_in'] = False
            st.rerun()

    st.title("Sistem PBD & Analisis Prestasi")
    st.write("**SK LKTP Linggiu**")

    # Muat naik data sedia ada
    df_database = load_data()

    # --- MENU 1: PENGISIAN DATA ---
    if pilihan_menu == "1. Pengisian Data":
        st.subheader("📝 Borang Pentaksiran Baru")
        
        # Form Input Guru
        c1, c2 = st.columns(2)
        with c1:
            nama_guru = st.text_input("Nama Guru")
            subjek = st.selectbox("Subjek", ["Bahasa Melayu", "Bahasa Inggeris", "Matematik", "Sains", "Sejarah", "P.Islam", "RBT", "PJPK", "PSV"])
            kelas = st.selectbox("Kelas", ["4 Cemerlang", "5 Gemilang", "6 Terbilang"])
        with c2:
            sk = st.text_input("SK", "1.0")
            sp = st.text_input("SP", "1.1")
            tarikh = st.date_input("Tarikh", datetime.date.today())

        st.info("Masukkan TP murid di bawah. Senarai ini boleh ditambah.")
        
        # Data Editor untuk Isi TP
        if 'input_table' not in st.session_state:
            st.session_state['input_table'] = pd.DataFrame({
                "Nama Murid": ["Ali", "Abu", "Siti", "Muthu", "Ah Chong"], 
                "TP": [1, 1, 1, 1, 1]
            })
            
        edited_df = st.data_editor(
            st.session_state['input_table'],
            num_rows="dynamic",
            column_config={"TP": st.column_config.NumberColumn(min_value=1, max_value=6, format="%d")},
            key="editor_pengisian"
        )
        
        col_btn1, col_btn2 = st.columns(2)
        
        # Butang 1: Simpan ke Database
        with col_btn1:
            if st.button("💾 Simpan Rekod Kekal"):
                if nama_guru:
                    # Persiapkan data untuk disimpan
                    data_to_save = edited_df.copy()
                    data_to_save["Kelas"] = kelas
                    data_to_save["Subjek"] = subjek
                    data_to_save["Tarikh"] = tarikh
                    data_to_save["Guru"] = nama_guru
                    data_to_save["SK"] = sk
                    data_to_save["SP"] = sp
                    
                    # Simpan ke CSV
                    save_to_database(data_to_save)
                    st.success("✅ Data berjaya disimpan ke dalam database!")
                else:
                    st.error("Sila isi Nama Guru.")

        # Butang 2: Generate PDF (Data Semasa)
        with col_btn2:
            if st.button("📄 Cetak PDF (Sesi Ini)"):
                 pdf_bytes = generate_pdf(nama_guru, subjek, kelas, sk, sp, tarikh, edited_df)
                 st.download_button("Download PDF", pdf_bytes, file_name=f"PBD_{kelas}_{subjek}.pdf", mime="application/pdf")

    # --- MENU 2: LIHAT REKOD TERDAHULU ---
    elif pilihan_menu == "2. Lihat Rekod Terdahulu":
        st.subheader("📂 Pangkalan Data Sekolah")
        
        if df_database.empty:
            st.warning("Belum ada rekod disimpan.")
        else:
            # Filter Data
            filter_kelas = st.selectbox("Tapis Ikut Kelas:", ["Semua"] + list(df_database["Kelas"].unique()))
            filter_subjek = st.selectbox("Tapis Ikut Subjek:", ["Semua"] + list(df_database["Subjek"].unique()))
            
            df_view = df_database.copy()
            if filter_kelas != "Semua":
                df_view = df_view[df_view["Kelas"] == filter_kelas]
            if filter_subjek != "Semua":
                df_view = df_view[df_view["Subjek"] == filter_subjek]
                
            st.dataframe(df_view, use_container_width=True)
            st.caption(f"Jumlah rekod dijumpai: {len(df_view)}")

    # --- MENU 3: ANALISIS AKHIR TAHUN (AVERAGE) ---
    elif pilihan_menu == "3. Analisis Akhir Tahun":
        st.subheader("📊 Analisis Purata Keseluruhan")
        st.write("Bahagian ini mengira purata TP setiap murid berdasarkan semua subjek yang telah dinilai.")
        
        if df_database.empty:
            st.warning("Tiada data untuk dianalisis.")
        else:
            pilih_kelas = st.selectbox("Pilih Kelas untuk Analisis:", df_database["Kelas"].unique())
            
            # Ambil data kelas tersebut sahaja
            df_analisis = df_database[df_database["Kelas"] == pilih_kelas]
            
            if not df_analisis.empty:
                # 1. Pivot Table: Baris=Nama, Lajur=Subjek, Isi=TP (Kita ambil purata jika ada duplikat subjek)
                pivot = df_analisis.pivot_table(index="Nama Murid", columns="Subjek", values="TP", aggfunc='mean')
                
                # 2. Kira "Average TP" (Purata bagi setiap murid merentas subjek)
                pivot["Purata Keseluruhan"] = pivot.mean(axis=1)
                
                # Format paparan supaya cantik (2 titik perpuluhan)
                st.dataframe(
                    pivot.style.format("{:.2f}"),
                    use_container_width=True
                    )
                
                st.write("### 🏆 Kedudukan Kelas")
                # Susun murid mengikut Purata tertinggi
                top_student = pivot.sort_values(by="Purata Keseluruhan", ascending=False).head(5)
                for i, (nama, row) in enumerate(top_student.iterrows()):
                    st.write(f"**{i+1}. {nama}** - Purata TP: {row['Purata Keseluruhan']:.2f}")
                
            else:
                st.info("Tiada data bagi kelas ini.")
