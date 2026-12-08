import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import matplotlib.pyplot as plt
import io
import json
from datetime import datetime
from urllib import request, error
from auth_supabase import (
    daftar_akun_baru,
    masuk_akun,
    ambil_kelas_siswa,
    gabung_kelas_dengan_kode,
    buat_kelas_baru,
    ambil_daftar_kelas_guru,
    simpan_hasil_kuis_siswa,
    ambil_riwayat_nilai_siswa,
    ambil_rekap_nilai_kelas_guru,
)

# Inisialisasi session_state bawaan aplikasi bila belum ada
URUTAN_MISI = ["Bumi", "Bulan", "Mars", "Merkurius", "Saturnus", "Jupiter"]
st.session_state.setdefault("auth_user", None)
st.session_state.setdefault("student_class", None)
st.session_state.setdefault("halaman", "beranda")
st.session_state.setdefault("planet_aktif", "Bumi")
st.session_state.setdefault("misi_selesai", set())
st.session_state.setdefault("mode_materi", "massa")
st.session_state.setdefault("topik_materi_fisika", "massa")
st.session_state.setdefault("skor_kuis", None)
st.session_state.setdefault("detail_kuis", [])
st.session_state.setdefault("nama_kadet", "Kadet Astronaut")
st.session_state.setdefault("kelas_siswa", "Kelas Umum")
st.session_state.setdefault("webhook_guru_url", "")
st.session_state.setdefault("log_rekap_guru", [])
st.session_state.setdefault("halaman_terpilih", "beranda")


def keluar_akun() -> None:
    """Membersihkan sesi autentikasi dan data kelas aktif saat pengguna keluar akun."""
    st.session_state.auth_user = None
    st.session_state.student_class = None
    st.session_state.halaman = "beranda"
    st.session_state.halaman_terpilih = "beranda"
    st.session_state.skor_kuis = None
    st.session_state.detail_kuis = []

# Konfigurasi halaman utama harus dipanggil paling awal sebelum elemen Streamlit lain
st.set_page_config(
    page_title="Gravity Adventure — Space Mission",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Terapkan tema luar angkasa gelap, font, kartu, tombol, dan tab agar tidak putih/monoton
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(circle at 15% 18%, rgba(56, 189, 248, 0.16) 0%, transparent 38%),
        radial-gradient(circle at 85% 15%, rgba(192, 132, 252, 0.16) 0%, transparent 40%),
        radial-gradient(circle at 50% 85%, rgba(251, 191, 36, 0.08) 0%, transparent 45%),
        linear-gradient(180deg, #050814 0%, #0b1124 55%, #070b19 100%);
    color: #f8fafc;
    font-family: 'Nunito', sans-serif;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        radial-gradient(1.5px 1.5px at 8% 12%, rgba(255,255,255,0.75), transparent),
        radial-gradient(2px 2px at 22% 38%, rgba(125,211,252,0.7), transparent),
        radial-gradient(1.5px 1.5px at 36% 18%, rgba(254,240,138,0.75), transparent),
        radial-gradient(2px 2px at 64% 24%, rgba(255,255,255,0.65), transparent),
        radial-gradient(1.5px 1.5px at 78% 52%, rgba(240,171,252,0.7), transparent),
        radial-gradient(2px 2px at 90% 28%, rgba(125,211,252,0.75), transparent),
        radial-gradient(1.5px 1.5px at 14% 76%, rgba(255,255,255,0.6), transparent),
        radial-gradient(2px 2px at 84% 82%, rgba(254,240,138,0.65), transparent);
    z-index: 0;
}

.block-container {
    position: relative;
    z-index: 1;
    padding-top: 2.8rem;
    padding-bottom: 2.5rem;
}

/* Samarkan/ratakan header bawaan Streamlit agar tidak menumpuk atau memotong bagian atas */
[data-testid="stHeader"] {
    background: rgba(5, 8, 20, 0.72) !important;
    backdrop-filter: blur(8px);
}

h1, h2, h3, h4, .hero-title {
    font-family: 'Fredoka', sans-serif !important;
    color: #f8fafc;
}

p, span, label, div {
    color: #e2e8f0;
}

.hero-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.45);
    color: #7dd3fc !important;
    font-weight: 800;
    font-size: 0.82rem;
    letter-spacing: 0.06em;
    padding: 6px 14px;
    border-radius: 999px;
    margin-bottom: 10px;
}

.hero-title {
    background: linear-gradient(90deg, #ffffff 0%, #7dd3fc 52%, #fbbf24 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700 !important;
    line-height: 1.15;
}

.hero-subtitle {
    color: #cbd5e1 !important;
    line-height: 1.65;
}

.role-highlight-card,
.calc-panel,
.feature-card,
.planet-card,
.mission-hud,
.metric-box,
.materi-box {
    background: linear-gradient(145deg, rgba(15, 23, 42, 0.88), rgba(23, 37, 68, 0.82));
    border: 1px solid rgba(125, 211, 252, 0.24);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 12px 28px rgba(2, 6, 23, 0.55);
    backdrop-filter: blur(8px);
}

.role-highlight-card {
    margin-top: 14px;
    border-left: 4px solid #fbbf24;
}

.feature-card {
    height: 100%;
    text-align: left;
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.feature-card:hover {
    transform: translateY(-3px);
    border-color: #38bdf8;
}

.feature-icon {
    font-size: 1.8rem;
    margin-bottom: 8px;
}

.feature-title {
    font-family: 'Fredoka', sans-serif;
    font-size: 1.12rem;
    color: #f8fafc !important;
    margin-bottom: 6px;
}

.feature-desc {
    font-size: 0.9rem;
    color: #cbd5e1 !important;
    line-height: 1.5;
}

.mission-hud {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
    margin: 10px 0 16px 0;
}

.hud-pill {
    background: rgba(56, 189, 248, 0.16);
    border: 1px solid #38bdf8;
    color: #7dd3fc !important;
    font-weight: 700;
    padding: 8px 14px;
    border-radius: 999px;
    font-size: 0.9rem;
}

.planet-card {
    text-align: center;
    border-width: 1.8px;
}

.planet-name {
    font-family: 'Fredoka', sans-serif;
    font-size: 1.65rem;
    color: #ffffff !important;
    margin-top: 8px;
}

.planet-nickname {
    color: #cbd5e1 !important;
    font-size: 0.92rem;
    margin-bottom: 10px;
}

.gravity-pill {
    display: inline-block;
    background: rgba(2, 6, 23, 0.65);
    border: 1.5px solid #38bdf8;
    border-radius: 999px;
    padding: 6px 14px;
    font-weight: 800;
    font-size: 0.92rem;
}

.metric-box {
    text-align: center;
    padding: 14px 12px;
}

.metric-label {
    font-size: 0.85rem;
    color: #94a3b8 !important;
    font-weight: 700;
}

.metric-value {
    font-family: 'Fredoka', sans-serif;
    font-size: 1.45rem;
    margin-top: 4px;
}

.formula-banner {
    background: rgba(14, 116, 144, 0.25);
    border: 1px solid rgba(56, 189, 248, 0.45);
    border-radius: 14px;
    padding: 12px 16px;
    margin-top: 12px;
    color: #f8fafc !important;
    line-height: 1.5;
}

/* Styling input, form, tab, dan tombol Streamlit */
[data-testid="stForm"] {
    background: linear-gradient(145deg, rgba(15, 23, 42, 0.9), rgba(23, 37, 68, 0.85));
    border: 1px solid rgba(125, 211, 252, 0.28);
    border-radius: 18px;
    padding: 20px 22px;
}

.stTextInput input, .stNumberInput input {
    background-color: #090f21 !important;
    color: #f8fafc !important;
    border: 1px solid rgba(148, 163, 184, 0.4) !important;
    border-radius: 10px !important;
}

/* Samakan latar belakang tombol ikon mata pada input kata sandi */
[data-testid="stTextInput"] button {
    background-color: #0f172a !important;
    color: #cbd5e1 !important;
    border: 1px solid rgba(148, 163, 184, 0.35) !important;
    border-radius: 8px !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background-color: #090f21 !important;
    color: #f8fafc !important;
    border-color: rgba(148, 163, 184, 0.4) !important;
    border-radius: 10px !important;
}

/* Perbaiki kontras daftar opsi dropdown (Guru / Siswa) agar gelap & teks putih jelas terbaca */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="menu"],
ul[role="listbox"],
ul[data-baseweb="menu"] {
    background-color: #0f172a !important;
    color: #f8fafc !important;
    border: 1px solid rgba(125, 211, 252, 0.5) !important;
    border-radius: 10px !important;
}

li[role="option"],
li[role="option"] *,
ul[role="listbox"] li,
ul[role="listbox"] li *,
div[data-baseweb="menu"] li,
div[data-baseweb="menu"] li * {
    background-color: #0f172a !important;
    color: #f8fafc !important;
}

li[role="option"]:hover,
li[role="option"]:hover *,
li[role="option"][aria-selected="true"],
li[role="option"][aria-selected="true"] *,
ul[role="listbox"] li:hover,
ul[role="listbox"] li:hover * {
    background-color: #1e3a8a !important;
    color: #7dd3fc !important;
}

/* Perbaiki kontras kotak notifikasi st.success, st.error, st.warning, st.info (termasuk feedback misi planet) */
[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background-color: #0f172a !important;
    border-radius: 12px !important;
    border: 1.5px solid #38bdf8 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div,
[data-testid="stAlert"] strong {
    color: #f8fafc !important;
}

li[role="option"]:hover,
li[role="option"][aria-selected="true"],
ul[role="listbox"] li:hover {
    background-color: #1e3a8a !important;
    color: #7dd3fc !important;
}

/* Perbaiki kontras kotak notifikasi st.success, st.error, st.warning, st.info (termasuk feedback misi planet) */
[data-testid="stAlert"] {
    background-color: rgba(15, 23, 42, 0.94) !important;
    border-radius: 12px !important;
    border-width: 1.5px !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {
    color: #f8fafc !important;
}

.stButton > button,
[data-testid="stFormSubmitButton"] > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #0284c7 0%, #2563eb 55%, #4f46e5 100%) !important;
    color: #ffffff !important;
    border: 1px solid rgba(125, 211, 252, 0.45) !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease !important;
}

.stButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(37, 99, 235, 0.45) !important;
}

button[data-baseweb="tab"] {
    background-color: rgba(15, 23, 42, 0.7) !important;
    color: #cbd5e1 !important;
    border-radius: 10px 10px 0 0 !important;
    font-weight: 700 !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    background-color: rgba(30, 58, 138, 0.85) !important;
    color: #7dd3fc !important;
}
</style>
""", unsafe_allow_html=True)

ILUSTRASI_PORTAL_ANGKASA = """
<!DOCTYPE html>
<html>
<head>
<style>
  body { margin: 0; padding: 0; background: transparent; display: flex; justify-content: center; overflow: hidden; }
  @keyframes portalFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
  }
  .portal-float { animation: portalFloat 4s ease-in-out infinite; }
</style>
</head>
<body>
<div class="portal-float">
<svg width="380" height="300" viewBox="0 0 420 320" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="portalGlow" cx="50%" cy="50%" r="55%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.35"/>
      <stop offset="65%" stop-color="#6366f1" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rocketBody" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </linearGradient>
  </defs>
  <circle cx="210" cy="160" r="140" fill="url(#portalGlow)"/>
  <ellipse cx="210" cy="160" rx="125" ry="42" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-dasharray="8 6" opacity="0.7" transform="rotate(-16 210 160)"/>
  <circle cx="95" cy="82" r="24" fill="#f59e0b" opacity="0.9"/>
  <circle cx="325" cy="235" r="18" fill="#a855f7" opacity="0.85"/>
  <g transform="translate(210, 155) rotate(28)">
    <path d="M 0 -68 C 28 -36, 28 24, 18 44 L -18 44 C -28 24, -28 -36, 0 -68 Z" fill="url(#rocketBody)" stroke="#94a3b8" stroke-width="2.5"/>
    <circle cx="0" cy="-14" r="13" fill="#0ea5e9" stroke="#e0f2fe" stroke-width="3"/>
    <path d="M -20 20 L -38 42 L -18 38 Z" fill="#ef4444"/>
    <path d="M 20 20 L 38 42 L 18 38 Z" fill="#ef4444"/>
    <path d="M -10 46 Q 0 76 10 46 Z" fill="#fbbf24"/>
  </g>
</svg>
</div>
</body>
</html>
"""

portal_akun_container = st.empty()

# Tampilkan Portal Masuk/Daftar HANYA ketika pengguna belum login
if not st.session_state.auth_user:
    with portal_akun_container.container():
        st.markdown('<div class="hero-badge">🌌 GRAVITY ADVENTURE — PORTAL AKUN</div>', unsafe_allow_html=True)
        st.markdown('<h1 class="hero-title" style="font-size:2.4rem; margin-bottom:6px;">Masuk atau Daftar Akun</h1>', unsafe_allow_html=True)
        st.markdown(
            '<p class="hero-subtitle" style="margin-bottom:18px;">'
            'Masuk sebagai <b>Guru</b> untuk membuat kelas &amp; memantau nilai siswa, atau masuk sebagai <b>Siswa</b> '
            'untuk menjelajahi simulasi gravitasi planet dan menyimpan skor kuis.'
            '</p>',
            unsafe_allow_html=True
        )

        col_portal, col_ilustrasi = st.columns([1.25, 1], gap="large")

        with col_ilustrasi:
            components.html(ILUSTRASI_PORTAL_ANGKASA, height=320)

        with col_portal:
            tab_login, tab_daftar = st.tabs(["🔑 Masuk (Login)", "📝 Daftar Akun Baru"])

            with tab_login:
                with st.form("form_login_supabase"):
                    st.markdown('<div style="font-family:\'Fredoka\',sans-serif; color:#7dd3fc; font-size:1.15rem; margin-bottom:8px;">🛸 Masuk ke Pusat Kendali</div>', unsafe_allow_html=True)
                    email_login = st.text_input("📧 Email:", placeholder="contoh: kadet@sekolah.sch.id")
                    password_login = st.text_input("🔒 Kata Sandi:", type="password", placeholder="Masukkan kata sandi")
                    btn_login = st.form_submit_button("🚀 Masuk ke Gravity Adventure", use_container_width=True)
                    if btn_login:
                        ok_login, pesan_login, data_user = masuk_akun(email_login, password_login)
                        if ok_login and data_user:
                            st.session_state.auth_user = data_user
                            st.session_state.halaman = "beranda"
                            if data_user["role"] == "student":
                                st.session_state.student_class = ambil_kelas_siswa(
                                    data_user["access_token"], data_user["user_id"]
                                )
                            st.rerun()
                        else:
                            st.error(pesan_login)

            with tab_daftar:
                with st.form("form_daftar_supabase"):
                    st.markdown('<div style="font-family:\'Fredoka\',sans-serif; color:#fbbf24; font-size:1.15rem; margin-bottom:8px;">🌟 Registrasi Kadet atau Pengajar</div>', unsafe_allow_html=True)
                    peran_label = st.selectbox(
                        "🎭 Pilih Peran Akun:",
                        options=["Siswa (Kadet Astronaut)", "Guru (Pengajar)"]
                    )
                    role_kode = "teacher" if "Guru" in peran_label else "student"
                    nama_lengkap = st.text_input("🧑‍🚀 Nama Lengkap:", placeholder="Contoh: Nur Iklima")
                    email_daftar = st.text_input("📧 Email:", placeholder="nama@email.com")
                    password_daftar = st.text_input("🔒 Kata Sandi (minimal 6 karakter):", type="password", placeholder="Minimal 6 karakter")
                    btn_daftar = st.form_submit_button("✨ Buat Akun Baru", use_container_width=True)
                    if btn_daftar:
                        if len(password_daftar) < 6:
                            st.error("Kata sandi minimal 6 karakter.")
                        else:
                            ok_daftar, pesan_daftar = daftar_akun_baru(
                                email_daftar, password_daftar, nama_lengkap, role_kode
                            )
                            if ok_daftar:
                                st.success(pesan_daftar)
                            else:
                                st.error(pesan_daftar)

    # Jika belum login, hentikan render halaman utama agar portal login/daftar tetap tampil
    st.stop()
else:
    portal_akun_container.empty()

user_aktif = st.session_state.auth_user

# Jika siswa sudah login tetapi belum tergabung ke kelas manapun, minta Kode Kelas
if user_aktif["role"] == "student" and not st.session_state.student_class:
    kol_top_l, kol_top_r = st.columns([6, 1.5])
    with kol_top_l:
        st.markdown('<div class="hero-badge">🏫 GABUNG KELAS SISWA</div>', unsafe_allow_html=True)
        st.markdown(f'<h1 class="hero-title" style="font-size:2.2rem;">Halo, {user_aktif["full_name"]}!</h1>', unsafe_allow_html=True)
    with kol_top_r:
        st.write("")
        if st.button("🚪 Keluar Akun", key="logout_gabung_kelas", use_container_width=True):
            keluar_akun()
            st.rerun()

    st.markdown("""
    <div class="calc-panel" style="border-color:#fbbf24; margin-bottom:14px;">
        <h4 style="color:#fbbf24; margin-top:0; margin-bottom:6px;">🔑 Aktivasi Kode Kelas Ekspedisi</h4>
        <p style="color:#e2e8f0; margin-bottom:0;">
            Masukkan <b>Kode Kelas</b> yang dibagikan gurumu agar kamu dapat mulai menjelajahi planet dan menyimpan nilai kuis otomatis.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("form_gabung_kelas_siswa"):
        kode_input = st.text_input("🔑 Kode Kelas:", placeholder="Contoh: GRV8A2")
        btn_gabung = st.form_submit_button("🚀 Gabung ke Kelas", use_container_width=True)
        if btn_gabung:
            ok_gabung, pesan_gabung, info_kelas = gabung_kelas_dengan_kode(
                user_aktif["access_token"], user_aktif["user_id"], kode_input
            )
            if ok_gabung and info_kelas:
                st.session_state.student_class = info_kelas
                st.success(pesan_gabung)
                st.rerun()
            else:
                st.error(pesan_gabung)
    st.stop()

# Sinkronkan nama kadet & kelas aktif untuk halaman misi, sertifikat, dan kuis
st.session_state.nama_kadet = user_aktif["full_name"]
st.session_state.kelas_siswa = (
    st.session_state.student_class["class_name"]
    if st.session_state.student_class
    else "Kelas Umum"
)

try:
    from docx import Document
    DOCX_TERSEDIA = True
except ImportError:
    DOCX_TERSEDIA = False

try:
    from fpdf import FPDF
    PDF_TERSEDIA = True
except ImportError:
    PDF_TERSEDIA = False

# ---------------------------------------------------------
# 6. MODE GURU: DASHBOARD KELOLA KELAS & REKAP NILAI SISWA
# ---------------------------------------------------------
if user_aktif["role"] == "teacher":
    kol_judul, kol_logout = st.columns([5, 1.2])
    with kol_judul:
        st.markdown('<div class="hero-badge">👩‍🏫 MODE GURU — PORTAL PENGAJAR</div>', unsafe_allow_html=True)
        st.markdown(f'<h1 class="hero-title" style="font-size:2.3rem;">Selamat Datang, {user_aktif["full_name"]}</h1>', unsafe_allow_html=True)
    with kol_logout:
        st.write("")
        if st.button("🚪 Keluar Akun", use_container_width=True):
            keluar_akun()
            st.rerun()

    st.markdown("""
    <div class="calc-panel">
        <h4 style="color:#38bdf8; margin-top:0;">➕ Buat Kelas Baru & Bagikan Kode Kelas ke Siswa</h4>
        <p style="color:#cbd5e1; font-size:0.95rem; margin-bottom:0;">
            Buat kelas baru di bawah ini, lalu bagikan <b>Kode Kelas</b> yang muncul kepada siswa agar mereka bisa bergabung dan nilai kuismereka otomatis masuk ke rekap kelas.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("form_buat_kelas_guru"):
        c_nama, c_btn = st.columns([3, 1.2])
        with c_nama:
            nama_kelas_baru = st.text_input("Nama Kelas Baru:", placeholder="Contoh: Kelas VIII A - IPA")
        with c_btn:
            st.write("")
            st.write("")
            buat_ok = st.form_submit_button("✨ Buat Kelas", use_container_width=True)
        if buat_ok:
            ok, pesan = buat_kelas_baru(user_aktif["access_token"], user_aktif["user_id"], nama_kelas_baru)
            if ok:
                st.success(pesan)
                st.rerun()
            else:
                st.error(pesan)

    daftar_kelas = ambil_daftar_kelas_guru(user_aktif["access_token"], user_aktif["user_id"])
    st.markdown("### 📋 Daftar Kelas Milik Anda")
    if daftar_kelas:
        df_kelas = pd.DataFrame(daftar_kelas)[["class_name", "class_code", "created_at"]]
        df_kelas.columns = ["Nama Kelas", "Kode Kelas (Bagikan ke Siswa)", "Waktu Dibuat"]
        st.dataframe(df_kelas, use_container_width=True, hide_index=True)

        st.write("")
        st.markdown("### 📊 Rekap Nilai Kuis Siswa per Kelas")
        peta_kelas = {k["class_name"]: k["id"] for k in daftar_kelas}
        nama_kelas_terpilih = st.selectbox("Pilih Kelas untuk Melihat Nilai Siswa:", options=list(peta_kelas.keys()))
        id_kelas_terpilih = peta_kelas[nama_kelas_terpilih]

        hasil_rekap = ambil_rekap_nilai_kelas_guru(user_aktif["access_token"], id_kelas_terpilih)
        if isinstance(hasil_rekap, tuple) and len(hasil_rekap) == 2:
            data_rekap, err_rekap = hasil_rekap
        else:
            data_rekap, err_rekap = hasil_rekap or [], None

        if err_rekap:
            st.error(f"⚠️ {err_rekap}")
        elif data_rekap:
            df_rekap = pd.DataFrame(data_rekap)
            skor_valid = df_rekap["Skor Akhir"].dropna()
            rata_rata_kelas = float(skor_valid.mean()) if len(skor_valid) > 0 else 0.0
            jumlah_siswa = len(df_rekap)
            jumlah_selesai = int((df_rekap["Status Kuis"] == "Sudah Mengerjakan").sum())

            m1, m2, m3 = st.columns(3, gap="medium")
            with m1:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Jumlah Siswa Bergabung</div>
                    <div class="metric-value" style="color:#38bdf8;">{jumlah_siswa}</div>
                </div>
                """, unsafe_allow_html=True)
            with m2:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Sudah Mengerjakan Kuis</div>
                    <div class="metric-value" style="color:#4ade80;">{jumlah_selesai} / {jumlah_siswa}</div>
                </div>
                """, unsafe_allow_html=True)
            with m3:
                st.markdown(f"""
                <div class="metric-box" style="border-color:#fbbf24;">
                    <div class="metric-label">Rata-Rata Nilai Kelas</div>
                    <div class="metric-value" style="color:#fbbf24;">{rata_rata_kelas:.1f}</div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            st.dataframe(df_rekap, use_container_width=True, hide_index=True)

            slug_kelas = nama_kelas_terpilih.lower().replace(" ", "_")
            csv_bytes = df_rekap.to_csv(index=False).encode("utf-8")

            buffer_xlsx = io.BytesIO()
            try:
                with pd.ExcelWriter(buffer_xlsx, engine="openpyxl") as writer:
                    df_rekap.to_excel(writer, index=False, sheet_name="Rekap Nilai")
                xlsx_bytes = buffer_xlsx.getvalue()
            except Exception:
                xlsx_bytes = None

            kol_unduh1, kol_unduh2 = st.columns(2, gap="medium")
            with kol_unduh1:
                st.download_button(
                    label="📥 Unduh Rekap Nilai (.csv)",
                    data=csv_bytes,
                    file_name=f"rekap_nilai_{slug_kelas}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            with kol_unduh2:
                if xlsx_bytes is not None:
                    st.download_button(
                        label="📊 Unduh Rekap Nilai Excel (.xlsx)",
                        data=xlsx_bytes,
                        file_name=f"rekap_nilai_{slug_kelas}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
        else:
            st.info("Belum ada siswa yang bergabung ke kelas ini menggunakan Kode Kelas.")
    else:
        st.warning("Anda belum memiliki kelas. Silakan buat kelas pertama Anda pada form di atas.")
    st.stop()


def susun_payload_rekap_siswa() -> dict:
    """Menyusun data terstruktur hasil belajar siswa untuk dikirim ke guru."""
    jumlah_bintang = len(st.session_state.misi_selesai)
    total_pos = len(URUTAN_MISI)
    if st.session_state.skor_kuis is not None:
        benar = sum(1 for item in st.session_state.detail_kuis if item["benar"])
        info_kuis = f"{st.session_state.skor_kuis:.0f}/100 ({benar}/{len(BANK_SOAL_KUIS)})"
        skor_angka = round(st.session_state.skor_kuis, 1)
    else:
        info_kuis = "Belum dikerjakan"
        skor_angka = None

    planet_tuntas = ", ".join([p for p in URUTAN_MISI if p in st.session_state.misi_selesai]) or "-"
    return {
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "nama_kadet": st.session_state.nama_kadet,
        "kelas": st.session_state.kelas_siswa,
        "bintang": f"{jumlah_bintang}/{total_pos}",
        "planet_selesai": planet_tuntas,
        "skor_kuis": skor_angka,
        "ringkasan_kuis": info_kuis
    }


def kirim_rekap_ke_guru() -> tuple[bool, str]:
    """Mengirim rekap ke log guru dan ke Webhook URL (Google Apps Script) jika diisi."""
    payload = susun_payload_rekap_siswa()
    st.session_state.log_rekap_guru.append(payload)

    url_tujuan = st.session_state.webhook_guru_url.strip()
    if not url_tujuan:
        return True, (
            "Rekap berhasil dicatat ke **Panel Rekap Guru** pada sesi ini! "
            "(Isi URL Webhook Google Apps Script guru jika ingin otomatis masuk ke Google Sheet lintas perangkat)."
        )

    try:
        data_bytes = json.dumps(payload).encode("utf-8")
        req = request.Request(
            url_tujuan,
            data=data_bytes,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with request.urlopen(req, timeout=8) as resp:
            _ = resp.read()
        return True, "Rekap berhasil dikirim langsung ke sistem/Google Sheet guru sekaligus tercatat di Panel Rekap Guru!"
    except error.URLError as exc:
        return False, f"Rekap tercatat di Panel Guru lokal, tetapi gagal mengirim ke URL guru: {exc.reason}"
    except Exception as exc:
        return False, f"Rekap tercatat di Panel Guru lokal, tetapi terjadi kendala saat mengirim ke URL guru: {exc}"


def buat_ringkasan_hasil_belajar() -> str:
    """Menyusun teks rekap misi planet dan skor kuis akhir siswa untuk diunduh."""
    jumlah_bintang = len(st.session_state.misi_selesai)
    total_pos = len(URUTAN_MISI)
    baris_misi = []
    for nama_p in URUTAN_MISI:
        status = "SELESAI (⭐)" if nama_p in st.session_state.misi_selesai else "BELUM SELESAI (☆)"
        baris_misi.append(f"- {nama_p} (g = {PLANET_DATA[nama_p]['g']:.2f} m/s²): {status}")

    if st.session_state.skor_kuis is not None:
        benar = sum(1 for item in st.session_state.detail_kuis if item["benar"])
        info_kuis = f"{st.session_state.skor_kuis:.0f}/100 ({benar}/{len(BANK_SOAL_KUIS)} soal benar)"
    else:
        info_kuis = "Belum dikerjakan"

    return (
        "=========================================================\n"
        "REKAP HASIL BELAJAR - SPACE MISSION: GRAVITY EXPLORER\n"
        "=========================================================\n"
        f"Nama Kadet Astronaut : {st.session_state.nama_kadet}\n"
        f"Kelas                : {st.session_state.kelas_siswa}\n"
        f"Bintang Misi Diraih   : {jumlah_bintang} dari {total_pos} Planet\n"
        f"Skor Kuis Akhir      : {info_kuis}\n\n"
        "Status Misi Tiap Planet:\n"
        + "\n".join(baris_misi)
        + "\n=========================================================\n"
    )


def buat_rekap_word_bytes() -> bytes | None:
    """Membuat dokumen Word (.docx) berisi rekap hasil belajar siswa."""
    if not DOCX_TERSEDIA:
        return None
    try:
        doc = Document()
        doc.add_heading("Rekap Hasil Belajar — Space Mission: Gravity Explorer", level=1)

        jumlah_bintang = len(st.session_state.misi_selesai)
        total_pos = len(URUTAN_MISI)
        if st.session_state.skor_kuis is not None:
            benar = sum(1 for item in st.session_state.detail_kuis if item["benar"])
            info_kuis = f"{st.session_state.skor_kuis:.0f}/100 ({benar}/{len(BANK_SOAL_KUIS)} soal benar)"
        else:
            info_kuis = "Belum dikerjakan"

        doc.add_paragraph(f"Nama Kadet Astronaut : {st.session_state.nama_kadet}")
        doc.add_paragraph(f"Kelas                : {st.session_state.kelas_siswa}")
        doc.add_paragraph(f"Bintang Misi Diraih   : {jumlah_bintang} dari {total_pos} Planet")
        doc.add_paragraph(f"Skor Kuis Akhir      : {info_kuis}")

        doc.add_heading("Status Misi Tiap Planet", level=2)
        tabel = doc.add_table(rows=1, cols=3)
        hdr_cells = tabel.rows[0].cells
        hdr_cells[0].text = "Planet"
        hdr_cells[1].text = "Gravitasi g (m/s²)"
        hdr_cells[2].text = "Status Misi"

        for nama_p in URUTAN_MISI:
            status = "Selesai" if nama_p in st.session_state.misi_selesai else "Belum Selesai"
            row_cells = tabel.add_row().cells
            row_cells[0].text = nama_p
            row_cells[1].text = f"{PLANET_DATA[nama_p]['g']:.2f}"
            row_cells[2].text = status

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    except Exception:
        return None


def buat_rekap_pdf_bytes() -> bytes | None:
    """Membuat dokumen PDF (.pdf) berisi rekap hasil belajar siswa."""
    if not PDF_TERSEDIA:
        return None
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 15)
        pdf.cell(0, 10, "Rekap Hasil Belajar - Gravity Adventure", ln=True)
        pdf.ln(3)

        jumlah_bintang = len(st.session_state.misi_selesai)
        total_pos = len(URUTAN_MISI)
        if st.session_state.skor_kuis is not None:
            benar = sum(1 for item in st.session_state.detail_kuis if item["benar"])
            info_kuis = f"{st.session_state.skor_kuis:.0f}/100 ({benar}/{len(BANK_SOAL_KUIS)} benar)"
        else:
            info_kuis = "Belum dikerjakan"

        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 8, f"Nama Kadet Astronaut : {st.session_state.nama_kadet}", ln=True)
        pdf.cell(0, 8, f"Kelas                : {st.session_state.kelas_siswa}", ln=True)
        pdf.cell(0, 8, f"Bintang Misi Diraih   : {jumlah_bintang} dari {total_pos} Planet", ln=True)
        pdf.cell(0, 8, f"Skor Kuis Akhir      : {info_kuis}", ln=True)
        pdf.ln(4)

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Status Misi Tiap Planet:", ln=True)
        pdf.set_font("Helvetica", "", 11)
        for nama_p in URUTAN_MISI:
            status = "Selesai" if nama_p in st.session_state.misi_selesai else "Belum Selesai"
            g_val = PLANET_DATA[nama_p]["g"]
            pdf.cell(0, 7, f"- {nama_p} (g = {g_val:.2f} m/s^2): {status}", ln=True)

        keluaran = pdf.output(dest="S")
        if isinstance(keluaran, bytearray):
            return bytes(keluaran)
        if isinstance(keluaran, str):
            return keluaran.encode("latin-1")
        return keluaran
    except Exception:
        return None


# ---------------------------------------------------------
# 7. DATABASE PLANET, ANIMASI LOMPATAN & TANTANGAN MISI
# ---------------------------------------------------------
PLANET_DATA = {
    "Bumi": {
        "pos": 1,
        "g": 9.81,
        "julukan": "Markas Latihan — Planet Biru",
        "suasana_label": "🌤️ Langit Biru & Padang Hijau",
        "warna_badge": "#38bdf8",
        "warna_tanah": "#22c55e",
        "warna_langit": "#0284c7",
        "fakta": "Satu-satunya planet dengan air cair melimpah dan percepatan gravitasi standar g = 9,81 m/s².",
        "fakta_ekstra": [
            "Nilai g = 9,81 m/s² menjadi acuan utama kalibrasi alat ukur gaya berat di fisika.",
            "Gravitasi Bumi menjaga lapisan atmosfer tetap menyelimuti permukaan sehingga manusia dapat bernapas.",
            "Dengan daya dorong lompatan normal, manusia rata-rata melompat setinggi 0,50 meter di Bumi."
        ],
        "misi_judul": "Misi 1: Kalibrasi Timbangan Pesawat",
        "misi_deskripsi": "Sebelum lepas landas dari Bumi, ujilah sistem kalkulator pesawat! Masukkan massa astronaut sebesar 60 kg pada panel simulasi, lalu laporkan berapa gaya beratnya (W) di Bumi.",
        "misi_pertanyaan": "Berapakah gaya berat (W) astronaut bermassa 60 kg di Bumi (g = 9,81 m/s²)?",
        "misi_pilihan": [
            "A. 60,00 Newton",
            "B. 98,10 Newton",
            "C. 588,60 Newton",
            "D. 600,00 Newton"
        ],
        "misi_jawaban": "C. 588,60 Newton",
        "misi_penjelasan": "Tepat sekali! Menggunakan rumus W = m × g = 60 kg × 9,81 m/s² = 588,60 Newton.",
        "topik_materi": {
            "massa": {
                "tab": "⚖️ 1. Massa Patokan (kg)",
                "judul": "⚖️ Massa sebagai Patokan Utama di Bumi",
                "warna": "#4ade80",
                "isi": (
                    "<b>Massa</b> adalah banyaknya materi pada benda dan diukur dalam <b>kilogram (kg)</b>. "
                    "Benda yang kamu atur di simulasi ini bermassa <b>{massa_kg:.1f} kg</b>—angka inilah yang menjadi patokan "
                    "saat kita membawanya terbang ke planet lain."
                )
            },
            "berat": {
                "tab": "🏋️ 2. Berat Acuan Bumi (N)",
                "judul": "🏋️ Gaya Berat Standar di Bumi (g = 9,81 m/s²)",
                "warna": "#fbbf24",
                "isi": (
                    "<b>Berat (W)</b> adalah gaya tarik gravitasi Bumi pada massa benda dengan rumus <b>W = m × g</b>. "
                    "Untuk massa <b>{massa_kg:.1f} kg</b>, gaya beratnya di Bumi adalah <b>{berat_bumi:.2f} N</b>. "
                    "Nilai ini sering dijadikan pembanding untuk melihat seberapa ringan atau berat benda di planet lain."
                )
            },
            "beda": {
                "tab": "⚡ 3. Timbangan vs Fisika",
                "judul": "⚡ Kenapa 'Berat Badan' Pakai Satuan kg?",
                "warna": "#38bdf8",
                "isi": (
                    "Dalam percakapan sehari-hari kita sering bilang <i>'berat benda {massa_kg:.1f} kg'</i>, padahal secara fisika "
                    "<b>{massa_kg:.1f} kg</b> adalah <b>massa</b>, sedangkan gaya beratnya adalah <b>{berat_newton:.2f} N</b>. "
                    "Timbangan rumah tangga memang dikalibrasi dengan gravitasi Bumi agar menampilkan nilai massa secara praktis."
                )
            }
        },
        "dekor_svg": """
          <ellipse cx="75" cy="52" rx="22" ry="7" fill="#ffffff" opacity="0.75"/>
          <ellipse cx="83" cy="49" rx="13" ry="6" fill="#ffffff" opacity="0.85"/>
          <ellipse cx="330" cy="46" rx="26" ry="8" fill="#ffffff" opacity="0.7"/>
          <path d="M 0 245 Q 90 225 180 245 T 360 245 L 500 245 L 500 295 L 0 295 Z" fill="#16a34a" opacity="0.55"/>
        """,
        "svg": """
        <svg width="110" height="110" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="gradBumi" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#38bdf8"/>
              <stop offset="65%" stop-color="#0284c7"/>
              <stop offset="100%" stop-color="#1e3a8a"/>
            </radialGradient>
          </defs>
          <circle cx="60" cy="60" r="44" fill="url(#gradBumi)"/>
          <path d="M 38 35 Q 52 28 58 42 Q 62 55 46 60 Q 32 52 38 35 Z" fill="#4ade80"/>
          <path d="M 68 48 Q 84 44 88 60 Q 84 78 68 74 Q 60 62 68 48 Z" fill="#22c55e"/>
          <path d="M 42 74 Q 55 72 58 86 Q 45 92 38 82 Z" fill="#4ade80"/>
          <ellipse cx="48" cy="30" rx="14" ry="4" fill="#ffffff" opacity="0.7"/>
        </svg>
        """
    },
    "Bulan": {
        "pos": 2,
        "g": 1.62,
        "julukan": "Satelit Alami Bumi",
        "suasana_label": "🌑 Vakum Gelap & Kawah Berbatu",
        "warna_badge": "#cbd5e1",
        "warna_tanah": "#94a3b8",
        "warna_langit": "#090d16",
        "fakta": "Gravitasi Bulan hanya 1,62 m/s² (seperenam Bumi)! Astronaut dapat melayang tinggi saat melompat.",
        "fakta_ekstra": [
            "Dengan gravitasi 1,62 m/s², lompatanmu di Bulan bisa mencapai 6 kali lebih tinggi dibanding di Bumi!",
            "Meski gaya berat menjadi jauh lebih ringan, massa tubuh astronaut tidak berkurang sedikit pun.",
            "Tarikan gravitasi Bulan menyebabkan fenomena pasang surut air laut di Bumi."
        ],
        "misi_judul": "Misi 2: Eksperimen Lompatan Kawah Bulan",
        "misi_deskripsi": "Amati animasi lompatan astronaut di layar simulasi Bulan! Gravitasi Bulan yang sangat kecil membuat astronaut melambung tinggi dan turun perlahan.",
        "misi_pertanyaan": "Jika astronaut bermassa 70 kg mendarat di Bulan, pernyataan manakah yang BENAR?",
        "misi_pilihan": [
            "A. Massanya menyusut menjadi 11,6 kg karena gravitasinya kecil",
            "B. Massanya tetap 70 kg, tetapi gaya beratnya turun menjadi 113,40 N",
            "C. Gaya beratnya tetap 686,70 N sama seperti saat di Bumi",
            "D. Astronaut tidak memiliki massa maupun berat saat di Bulan"
        ],
        "misi_jawaban": "B. Massanya tetap 70 kg, tetapi gaya beratnya turun menjadi 113,40 N",
        "misi_penjelasan": "Luar biasa! Massa selalu tetap (70 kg), sedangkan gaya berat berubah mengikuti gravitasi: W = 70 × 1,62 = 113,40 N.",
        "topik_materi": {
            "massa": {
                "tab": "⚖️ 1. Massa Tetap di Bulan",
                "judul": "⚖️ Melayang di Bulan, Massa Tetap {massa_kg:.1f} kg",
                "warna": "#4ade80",
                "isi": (
                    "Walau lompatan di Bulan terlihat ringan dan melayang, jumlah materi penyusun benda <b>tidak berkurang</b>. "
                    "Massa benda tetap <b>{massa_kg:.1f} kg</b> karena gravitasi Bulan yang kecil tidak menghilangkan materi benda."
                )
            },
            "berat": {
                "tab": "🌙 2. Berat Menyusut ~6×",
                "judul": "🌙 Gaya Berat Turun Drastis di Bulan (g = 1,62 m/s²)",
                "warna": "#fbbf24",
                "isi": (
                    "Karena gravitasi Bulan jauh lebih kecil dari Bumi, tarikan ke permukaan pun mengecil. "
                    "Benda bermassa <b>{massa_kg:.1f} kg</b> yang di Bumi beratnya <b>{berat_bumi:.2f} N</b>, "
                    "di Bulan gaya beratnya hanya <b>{berat_newton:.2f} N</b> ({rasio_bumi:.2f}× berat di Bumi)."
                )
            },
            "beda": {
                "tab": "🚀 3. Ringan ≠ Kurus",
                "judul": "🚀 Terasa Lebih Enteng Bukan Berarti Massanya Hilang",
                "warna": "#38bdf8",
                "isi": (
                    "Perbedaan utama <b>massa ({massa_kg:.1f} kg)</b> dan <b>berat ({berat_newton:.2f} N)</b> terlihat jelas di sini: "
                    "yang membuat langkah astronaut terasa ringan adalah <b>gaya beratnya</b> yang mengecil, bukan massanya yang menghilang."
                )
            }
        },
        "dekor_svg": """
          <circle cx="85" cy="50" r="18" fill="#e2e8f0" opacity="0.22"/>
          <ellipse cx="95" cy="252" rx="34" ry="7" fill="#475569" opacity="0.75"/>
          <ellipse cx="345" cy="256" rx="44" ry="8" fill="#475569" opacity="0.75"/>
          <circle cx="95" cy="252" r="24" fill="none" stroke="#cbd5e1" stroke-width="1.5" opacity="0.4"/>
        """,
        "svg": """
        <svg width="110" height="110" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="gradBulan" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#fef9c3"/>
              <stop offset="65%" stop-color="#e2e8f0"/>
              <stop offset="100%" stop-color="#94a3b8"/>
            </radialGradient>
          </defs>
          <circle cx="60" cy="60" r="42" fill="url(#gradBulan)"/>
          <circle cx="44" cy="48" r="9" fill="#cbd5e1" stroke="#94a3b8" stroke-width="1.5"/>
          <circle cx="72" cy="42" r="6" fill="#cbd5e1" stroke="#94a3b8" stroke-width="1.5"/>
          <circle cx="68" cy="72" r="10" fill="#cbd5e1" stroke="#94a3b8" stroke-width="1.5"/>
        </svg>
        """
    },
    "Mars": {
        "pos": 3,
        "g": 3.72,
        "julukan": "Si Planet Merah",
        "suasana_label": "🏜️ Senja Kemerahan & Bukit Pasir Besi",
        "warna_badge": "#f87171",
        "warna_tanah": "#dc2626",
        "warna_langit": "#7f1d1d",
        "fakta": "Memiliki gunung berapi raksasa Olympus Mons dan percepatan gravitasi g = 3,72 m/s².",
        "fakta_ekstra": [
            "Warna merah permukaan Mars berasal dari kandungan besi oksida (karat) pada batuan dan debunya.",
            "Gravitasi Mars sekitar 38% dari gravitasi Bumi, membuat robot penjelajah lebih ringan saat bergerak.",
            "Tinggi lompatan astronaut di Mars mencapai sekitar 2,6 kali lebih tinggi daripada di Bumi."
        ],
        "misi_judul": "Misi 3: Pendaratan Robot Rover Mars",
        "misi_deskripsi": "Kaki pendarat pesawat kargo Mars hanya dirancang menahan beban gaya berat maksimal 400 Newton. Gunakan kalkulator di atas untuk menguji massa robot Rover yang aman!",
        "misi_pertanyaan": "Jika sebuah robot Rover bermassa 100 kg diturunkan di Mars (g = 3,72 m/s²), berapakah gaya beratnya dan apakah aman mendarat?",
        "misi_pilihan": [
            "A. Beratnya 372,00 N — AMAN mendarat karena di bawah batas 400 N",
            "B. Beratnya 981,00 N — BAHAYA karena melebihi batas 400 N",
            "C. Beratnya 37,20 N — AMAN mendarat",
            "D. Beratnya 450,00 N — BAHAYA karena melebihi batas 400 N"
        ],
        "misi_jawaban": "A. Beratnya 372,00 N — AMAN mendarat karena di bawah batas 400 N",
        "misi_penjelasan": "Misi sukses! W = 100 kg × 3,72 m/s² = 372,00 N. Karena 372 N < 400 N, robot Rover mendarat dengan mulus!",
        "topik_materi": {
            "massa": {
                "tab": "🤖 1. Massa Rover Tetap",
                "judul": "🤖 Massa Peralatan & Rover Tetap {massa_kg:.1f} kg",
                "warna": "#4ade80",
                "isi": (
                    "Saat robot penjelajah tiba di Mars, massanya tetap <b>{massa_kg:.1f} kg</b>. "
                    "Massa menentukan seberapa banyak materi yang harus diangkut pesawat antariksa dari awal peluncuran."
                )
            },
            "berat": {
                "tab": "🏜️ 2. Beban Kaki Pendarat",
                "judul": "🏜️ Gaya Berat di Permukaan Mars (g = 3,72 m/s²)",
                "warna": "#fbbf24",
                "isi": (
                    "Kaki pendarat menahan <b>gaya berat (W = m × g)</b>, bukan sekadar angka kilogram. "
                    "Untuk massa <b>{massa_kg:.1f} kg</b>, gaya beratnya di Mars adalah <b>{berat_newton:.2f} N</b> "
                    "(dibanding <b>{berat_bumi:.2f} N</b> di Bumi)."
                )
            },
            "beda": {
                "tab": "📐 3. Kenapa Batasnya Newton?",
                "judul": "📐 Mengapa Insinyur Menghitung Berat dalam Newton?",
                "warna": "#38bdf8",
                "isi": (
                    "Karena <b>berat</b> adalah gaya tekan akibat gravitasi (<b>{berat_newton:.2f} N</b>), sedangkan <b>massa</b> "
                    "(<b>{massa_kg:.1f} kg</b>) adalah sifat intrinsik benda. Di Mars, gaya tekan ke tanah jauh lebih kecil dibanding di Bumi."
                )
            }
        },
        "dekor_svg": """
          <polygon points="40,242 105,192 170,242" fill="#991b1b" opacity="0.65"/>
          <polygon points="310,242 385,182 460,242" fill="#991b1b" opacity="0.65"/>
          <path d="M 0 245 Q 120 232 240 245 T 480 245 L 500 245 L 500 295 L 0 295 Z" fill="#b91c1c" opacity="0.6"/>
        """,
        "svg": """
        <svg width="110" height="110" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="gradMars" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#fca5a5"/>
              <stop offset="55%" stop-color="#ef4444"/>
              <stop offset="100%" stop-color="#7f1d1d"/>
            </radialGradient>
          </defs>
          <circle cx="60" cy="60" r="44" fill="url(#gradMars)"/>
          <ellipse cx="60" cy="20" rx="16" ry="5" fill="#ffffff" opacity="0.85"/>
          <path d="M 35 55 Q 55 48 75 58 Q 60 68 35 55 Z" fill="#991b1b" opacity="0.5"/>
          <circle cx="74" cy="74" r="8" fill="#b91c1c" opacity="0.5"/>
        </svg>
        """
    },
    "Merkurius": {
        "pos": 4,
        "g": 3.70,
        "julukan": "Planet Terkecil & Terdekat Matahari",
        "suasana_label": "☀️ Silau Matahari & Dataran Kawah Panas",
        "warna_badge": "#fbbf24",
        "warna_tanah": "#78716c",
        "warna_langit": "#451a03",
        "fakta": "Planet terkecil di tata surya dengan gravitasi 3,70 m/s², hampir kembar dengan gravitasi Mars!",
        "fakta_ekstra": [
            "Satu tahun di Merkurius hanya berlangsung selama 88 hari Bumi.",
            "Walau ukurannya jauh lebih kecil dari Mars, inti besi Merkurius sangat padat sehingga gravitasinya hampir sama (3,70 vs 3,72 m/s²).",
            "Suhu di Merkurius sangat ekstrem: mencapai 430°C di siang hari dan -180°C di malam hari."
        ],
        "misi_judul": "Misi 4: Misteri Gravitasi Kembar",
        "misi_deskripsi": "Bandingkan gaya berat benda bermassa 50 kg di Merkurius (g = 3,70 m/s²) dengan di Mars (g = 3,72 m/s²) menggunakan simulasi di atas.",
        "misi_pertanyaan": "Mengapa benda bermassa 50 kg di Merkurius (185,0 N) memiliki berat yang hampir sama dengan di Mars (186,0 N)?",
        "misi_pilihan": [
            "A. Karena jarak Merkurius dan Mars dari Matahari sama",
            "B. Karena percepatan gravitasi (g) kedua planet tersebut hampir sama",
            "C. Karena benda tidak dipengaruhi gravitasi di kedua planet",
            "D. Karena massa benda berubah menyesuaikan ukuran planet"
        ],
        "misi_jawaban": "B. Karena percepatan gravitasi (g) kedua planet tersebut hampir sama",
        "misi_penjelasan": "Benar! Gaya berat hanya bergantung pada massa benda (m) dan percepatan gravitasi (g). Karena g Merkurius (3,70) ≈ g Mars (3,72), beratnya pun hampir identik.",
        "topik_materi": {
            "massa": {
                "tab": "☀️ 1. Padat Tapi Massa Tetap",
                "judul": "☀️ Inti Padat Merkurius vs Massa Benda ({massa_kg:.1f} kg)",
                "warna": "#4ade80",
                "isi": (
                    "Merkurius punya inti besi yang sangat padat, namun hal itu tidak mengubah massa benda yang kamu bawa. "
                    "Massa benda tetap <b>{massa_kg:.1f} kg</b>."
                )
            },
            "berat": {
                "tab": "🔥 2. Berat Hampir Kembar",
                "judul": "🔥 Gaya Berat di Merkurius (g = 3,70 m/s²)",
                "warna": "#fbbf24",
                "isi": (
                    "Dengan g = 3,70 m/s², benda bermassa <b>{massa_kg:.1f} kg</b> memiliki berat <b>{berat_newton:.2f} N</b>—hampir "
                    "sama dengan di Mars karena nilai gravitasinya nyaris setara."
                )
            },
            "beda": {
                "tab": "🧭 3. Kunci Perbedaan W dan m",
                "judul": "🧭 Massa Bergantung Materi, Berat Bergantung g",
                "warna": "#38bdf8",
                "isi": (
                    "<b>Massa ({massa_kg:.1f} kg)</b> tidak peduli pada medan gravitasi, sedangkan <b>berat ({berat_newton:.2f} N)</b> "
                    "selalu hasil perkalian massa dengan percepatan gravitasi planet tempat benda berada."
                )
            }
        },
        "dekor_svg": """
          <circle cx="385" cy="48" r="24" fill="#f59e0b" opacity="0.35"/>
          <circle cx="385" cy="48" r="14" fill="#fde047" opacity="0.7"/>
          <ellipse cx="110" cy="254" rx="28" ry="6" fill="#44403c" opacity="0.8"/>
          <ellipse cx="325" cy="250" rx="22" ry="5" fill="#44403c" opacity="0.8"/>
        """,
        "svg": """
        <svg width="110" height="110" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="gradMerkurius" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#e2e8f0"/>
              <stop offset="60%" stop-color="#94a3b8"/>
              <stop offset="100%" stop-color="#475569"/>
            </radialGradient>
          </defs>
          <circle cx="60" cy="60" r="44" fill="url(#gradMerkurius)"/>
          <circle cx="45" cy="45" r="8" fill="#64748b" opacity="0.5"/>
          <circle cx="75" cy="52" r="11" fill="#64748b" opacity="0.45"/>
          <circle cx="55" cy="78" r="7" fill="#64748b" opacity="0.5"/>
        </svg>
        """
    },
    "Saturnus": {
        "pos": 5,
        "g": 10.44,
        "julukan": "Permata Bercincin Tata Surya",
        "suasana_label": "🪐 Orbit Cincin Es & Langit Emas-Ungu",
        "warna_badge": "#e879f9",
        "warna_tanah": "#d97706",
        "warna_langit": "#3b0764",
        "fakta": "Dikelilingi cincin es megah dengan percepatan gravitasi 10,44 m/s² (hanya sedikit di atas Bumi!).",
        "fakta_ekstra": [
            "Cincin Saturnus tersusun dari miliaran bongkahan es dan debu antariksa yang mengorbit planet.",
            "Walau ukurannya 9 kali lebih lebar dari Bumi, massa jenis Saturnus sangat ringan sehingga gravitasinya hanya 10,44 m/s².",
            "Lihat animasi lompatan di atas: ketinggian lompatan astronaut di Saturnus hampir mirip dengan di Bumi!"
        ],
        "misi_judul": "Misi 5: Eksplorasi Raksasa Ringan",
        "misi_deskripsi": "Masukkan massa ransel peralatan sebesar 40 kg di Saturnus (g = 10,44 m/s²) dan perhatikan perbandingan beratnya terhadap Bumi.",
        "misi_pertanyaan": "Berapakah gaya berat ransel bermassa 40 kg di Saturnus?",
        "misi_pilihan": [
            "A. 392,40 Newton",
            "B. 417,60 Newton",
            "C. 991,60 Newton",
            "D. 104,40 Newton"
        ],
        "misi_jawaban": "B. 417,60 Newton",
        "misi_penjelasan": "Hebat! W = 40 kg × 10,44 m/s² = 417,60 Newton (hanya sedikit lebih berat dibanding di Bumi yang sebesar 392,40 N).",
        "topik_materi": {
            "massa": {
                "tab": "🪐 1. Raksasa Tapi Massa Tetap",
                "judul": "🪐 Ukuran Raksasa Saturnus Tidak Mengubah Massa ({massa_kg:.1f} kg)",
                "warna": "#4ade80",
                "isi": (
                    "Meski Saturnus jauh lebih besar daripada Bumi, massa benda yang kamu uji tetap <b>{massa_kg:.1f} kg</b>. "
                    "Besarnya ukuran planet tidak otomatis membuat massa benda ikut membesar."
                )
            },
            "berat": {
                "tab": "💍 2. Berat Nyaris Mirip Bumi",
                "judul": "💍 Gaya Berat di Saturnus (g = 10,44 m/s²)",
                "warna": "#fbbf24",
                "isi": (
                    "Gravitasi Saturnus (10,44 m/s²) hanya sedikit di atas Bumi (9,81 m/s²). "
                    "Jadi benda <b>{massa_kg:.1f} kg</b> memiliki berat <b>{berat_newton:.2f} N</b> (di Bumi <b>{berat_bumi:.2f} N</b>)."
                )
            },
            "beda": {
                "tab": "⚖️ 3. Ukuran ≠ Berat",
                "judul": "⚖️ Kenapa Planet Besar Belum Tentu Membuat Berat Melambung?",
                "warna": "#38bdf8",
                "isi": (
                    "Gaya berat (<b>{berat_newton:.2f} N</b>) ditentukan oleh <b>massa ({massa_kg:.1f} kg)</b> dan <b>gravitasi permukaan (g)</b>, "
                    "bukan semata-mata diameter planet."
                )
            }
        },
        "dekor_svg": """
          <g transform="translate(375, 62) rotate(-18)">
            <ellipse cx="0" cy="0" rx="46" ry="11" fill="none" stroke="#e879f9" stroke-width="4" opacity="0.55"/>
            <circle cx="0" cy="0" r="22" fill="#facc15" opacity="0.75"/>
          </g>
          <path d="M 0 242 Q 125 228 250 242 T 500 242 L 500 295 L 0 295 Z" fill="#b45309" opacity="0.55"/>
        """,
        "svg": """
        <svg width="110" height="110" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="gradSaturnus" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#fef08a"/>
              <stop offset="60%" stop-color="#eab308"/>
              <stop offset="100%" stop-color="#854d0e"/>
            </radialGradient>
          </defs>
          <g transform="rotate(-18 60 60)">
            <ellipse cx="60" cy="60" rx="54" ry="15" fill="none" stroke="#c084fc" stroke-width="6" opacity="0.75"/>
            <circle cx="60" cy="60" r="32" fill="url(#gradSaturnus)"/>
            <path d="M 6 60 A 54 15 0 0 0 114 60" fill="none" stroke="#e879f9" stroke-width="6" stroke-linecap="round"/>
          </g>
        </svg>
        """
    },
    "Jupiter": {
        "pos": 6,
        "g": 24.79,
        "julukan": "Misi Terakhir — Raksasa Gas Terbesar",
        "suasana_label": "🌪️ Badai Gas Raksasa & Tekanan Gravitasi Tinggi",
        "warna_badge": "#fb923c",
        "warna_tanah": "#c2410c",
        "warna_langit": "#5c1d0c",
        "fakta": "Planet terbesar di tata surya dengan gravitasi ekstrem g = 24,79 m/s² (2,53 kali lebih kuat dari Bumi)!",
        "fakta_ekstra": [
            "Lebih dari 1.300 planet seukuran Bumi dapat muat di dalam volume Jupiter.",
            "Perhatikan animasi astronaut di Jupiter: gaya tarik gravitasi menarik tubuh astronaut turun dengan sangat cepat!",
            "Bintik Merah Raksasa di Jupiter adalah badai raksasa yang telah berputar selama ratusan tahun."
        ],
        "misi_judul": "Misi Final 6: Tantangan Gravitasi Ekstrem Jupiter",
        "misi_deskripsi": "Mesin pendorong roket darurat hanya mampu mengangkat beban maksimal 1.000 Newton untuk lepas landas dari orbit atas Jupiter. Uji massa 50 kg di kalkulator!",
        "misi_pertanyaan": "Jika astronaut dan peralatan memiliki massa total 50 kg di Jupiter (g = 24,79 m/s²), berapakah gaya beratnya?",
        "misi_pilihan": [
            "A. 490,50 Newton (Roket sanggup lepas landas)",
            "B. 1.239,50 Newton (Terlalu berat! Harus mengurangi beban agar di bawah 1.000 N)",
            "C. 247,90 Newton (Roket sanggup lepas landas)",
            "D. 74,79 Newton (Roket sanggup lepas landas)"
        ],
        "misi_jawaban": "B. 1.239,50 Newton (Terlalu berat! Harus mengurangi beban agar di bawah 1.000 N)",
        "misi_penjelasan": "Sempurna, Komandan! W = 50 kg × 24,79 m/s² = 1.239,50 N. Karena melampaui daya dorong 1.000 N, beban harus dikurangi menjadi maksimal 40 kg (991,6 N)!",
        "topik_materi": {
            "massa": {
                "tab": "🌪️ 1. Massa Tidak Membengkak",
                "judul": "🌪️ Gravitasi Ekstrem Jupiter Tidak Menambah Massa ({massa_kg:.1f} kg)",
                "warna": "#4ade80",
                "isi": (
                    "Walau tarikan ke bawah sangat kuat, massa benda tetap <b>{massa_kg:.1f} kg</b>. "
                    "Jumlah materi di dalam benda tidak bertambah hanya karena berada di planet raksasa."
                )
            },
            "berat": {
                "tab": "🔥 2. Berat Melonjak ~2,5×",
                "judul": "🔥 Lonjakan Gaya Berat di Jupiter (g = 24,79 m/s²)",
                "warna": "#fbbf24",
                "isi": (
                    "Di Jupiter, gaya berat (<b>W = m × g</b>) melonjak tajam menjadi <b>{berat_newton:.2f} N</b> "
                    "untuk massa <b>{massa_kg:.1f} kg</b> (padahal di Bumi hanya <b>{berat_bumi:.2f} N</b>)."
                )
            },
            "beda": {
                "tab": "🛑 3. Dampak Nyata Perbedaan W & m",
                "judul": "🛑 Mengapa Berat Membatasi Lepas Landas, Bukan Massa?",
                "warna": "#38bdf8",
                "isi": (
                    "Gaya dorong roket harus melawan <b>gaya berat ({berat_newton:.2f} N)</b> yang menarik benda ke bawah, "
                    "sementara <b>massa ({massa_kg:.1f} kg)</b> tetap konstan di mana pun."
                )
            }
        },
        "dekor_svg": """
          <path d="M 0 115 Q 150 105 300 115 T 500 115" stroke="#fdba74" stroke-width="5" fill="none" opacity="0.28"/>
          <path d="M 0 148 Q 160 138 320 148 T 500 148" stroke="#fb923c" stroke-width="6" fill="none" opacity="0.25"/>
          <ellipse cx="385" cy="132" rx="22" ry="12" fill="#ef4444" opacity="0.45"/>
        """,
        "svg": """
        <svg width="110" height="110" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="gradJupiter" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#fed7aa"/>
              <stop offset="60%" stop-color="#f97316"/>
              <stop offset="100%" stop-color="#9a3412"/>
            </radialGradient>
          </defs>
          <circle cx="60" cy="60" r="46" fill="url(#gradJupiter)"/>
          <path d="M 18 45 Q 60 40 102 45" stroke="#ffedd5" stroke-width="6" fill="none" opacity="0.8"/>
          <path d="M 15 60 Q 60 55 105 60" stroke="#c2410c" stroke-width="7" fill="none" opacity="0.7"/>
          <path d="M 20 75 Q 60 70 100 75" stroke="#fed7aa" stroke-width="5" fill="none" opacity="0.8"/>
          <ellipse cx="74" cy="68" rx="11" ry="7" fill="#dc2626"/>
        </svg>
        """
    }
}

BANK_SOAL_KUIS = [
    {
        "no": 1,
        "pertanyaan": "Seorang astronaut memiliki massa 60 kg di Bumi. Jika ia melakukan perjalanan ke Bulan (g = 1,62 m/s²), berapakah massa astronaut tersebut di Bulan?",
        "pilihan": [
            "A. 9,72 kg",
            "B. 60,00 kg",
            "C. 97,20 kg",
            "D. 588,60 kg"
        ],
        "jawaban": "B. 60,00 kg",
        "pembahasan": "Massa adalah ukuran banyaknya materi penyusun benda sehingga nilainya selalu tetap (60 kg) di mana pun, termasuk di Bulan."
    },
    {
        "no": 2,
        "pertanyaan": "Rumus fisika yang tepat untuk menghitung gaya berat (W) suatu benda bermassa m pada medan gravitasi g adalah...",
        "pilihan": [
            "A. W = m / g",
            "B. W = m + g",
            "C. W = m × g",
            "D. W = g / m"
        ],
        "jawaban": "C. W = m × g",
        "pembahasan": "Gaya berat (W) dalam satuan Newton (N) merupakan hasil perkalian antara massa (m dalam kg) dan percepatan gravitasi (g dalam m/s²)."
    },
    {
        "no": 3,
        "pertanyaan": "Sebuah kotak peralatan bermassa 25 kg berada di Mars yang memiliki percepatan gravitasi g = 3,72 m/s². Berapakah gaya berat kotak tersebut di Mars?",
        "pilihan": [
            "A. 25,00 N",
            "B. 67,20 N",
            "C. 93,00 N",
            "D. 245,25 N"
        ],
        "jawaban": "C. 93,00 N",
        "pembahasan": "Menggunakan rumus W = m × g = 25 kg × 3,72 m/s² = 93,00 Newton."
    },
    {
        "no": 4,
        "pertanyaan": "Mengapa tinggi lompatan astronaut di Bulan jauh lebih tinggi dibanding di Bumi padahal tenaga otot astronaut diasumsikan sama?",
        "pilihan": [
            "A. Karena massa tubuh astronaut berkurang drastis di Bulan",
            "B. Karena percepatan gravitasi Bulan lebih kecil daripada Bumi sehingga gaya tarik ke bawah lebih lemah",
            "C. Karena di Bulan tidak ada gaya gesek tanah sama sekali",
            "D. Karena Bumi memiliki gravitasi nol"
        ],
        "jawaban": "B. Karena percepatan gravitasi Bulan lebih kecil daripada Bumi sehingga gaya tarik ke bawah lebih lemah",
        "pembahasan": "Gravitasi Bulan (1,62 m/s²) jauh lebih kecil daripada gravitasi Bumi (9,81 m/s²), sehingga gaya tarik ke bawah lebih kecil dan lompatan menjadi lebih tinggi."
    },
    {
        "no": 5,
        "pertanyaan": "Perbedaan paling mendasar antara massa dan berat dalam fisika adalah...",
        "pilihan": [
            "A. Massa bersatuan Newton, sedangkan berat bersatuan kilogram",
            "B. Massa selalu berubah tiap planet, sedangkan berat selalu tetap",
            "C. Massa menyatakan banyaknya materi (tetap, satuan kg), sedangkan berat adalah gaya gravitasi (bergantung g, satuan N)",
            "D. Massa hanya dimiliki benda padat, sedangkan berat hanya dimiliki benda cair"
        ],
        "jawaban": "C. Massa menyatakan banyaknya materi (tetap, satuan kg), sedangkan berat adalah gaya gravitasi (bergantung g, satuan N)",
        "pembahasan": "Massa (kg) bersifat tetap di setiap tempat, sedangkan berat (N) adalah gaya tarik gravitasi yang berubah sesuai nilai g."
    }
]


# ---------------------------------------------------------
# 8. FUNGSI KOMPONEN HTML/SVG ANIMASI LOMPATAN ASTRONAUT
# ---------------------------------------------------------
def buat_animasi_lompatan_astronaut(
    nama_planet: str,
    g_planet: float,
    warna_tanah: str,
    warna_langit: str,
    warna_aksen: str,
    suasana_label: str,
    dekor_svg: str
) -> str:
    g_bumi = 9.81
    rasio_g = g_bumi / g_planet
    tinggi_lompat_px = max(16, min(155, int(68 * rasio_g)))
    durasi_detik = max(0.85, min(3.4, round(1.55 * (rasio_g ** 0.45), 2)))
    tinggi_meter = 0.50 * rasio_g

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      body {{
        margin: 0;
        padding: 0;
        background: transparent;
        font-family: 'Segoe UI', sans-serif;
        overflow: hidden;
      }}
      .sim-box {{
        width: 100%;
        height: 295px;
        background: linear-gradient(180deg, #070b19 0%, {warna_langit} 76%, {warna_tanah} 76%, #0f172a 100%);
        border: 2px solid {warna_aksen};
        border-radius: 20px;
        position: relative;
        overflow: hidden;
        box-sizing: border-box;
      }}
      .hud-info {{
        position: absolute;
        top: 12px;
        left: 14px;
        right: 14px;
        display: flex;
        justify-content: space-between;
        color: #f8fafc;
        font-size: 12px;
        font-weight: 700;
        z-index: 5;
        gap: 8px;
      }}
      .badge-sim {{
        background: rgba(15, 23, 42, 0.82);
        border: 1px solid {warna_aksen};
        padding: 5px 11px;
        border-radius: 999px;
      }}
      .atmos-tag {{
        position: absolute;
        bottom: 10px;
        left: 14px;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(248, 250, 252, 0.25);
        color: #e2e8f0;
        font-size: 11px;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 999px;
        z-index: 5;
      }}
      @keyframes astronautJump {{
        0%, 100% {{
          transform: translate(-50%, 0px) scaleY(0.95) scaleX(1.04);
        }}
        12% {{
          transform: translate(-50%, -8px) scaleY(1.03) scaleX(0.97);
        }}
        50% {{
          transform: translate(-50%, -{tinggi_lompat_px}px) scaleY(1.0) scaleX(1.0);
        }}
        88% {{
          transform: translate(-50%, -6px) scaleY(1.02) scaleX(0.98);
        }}
      }}
      @keyframes shadowScale {{
        0%, 100% {{
          transform: translateX(-50%) scale(1.0);
          opacity: 0.65;
        }}
        50% {{
          transform: translateX(-50%) scale({max(0.25, round(1.0 - (tinggi_lompat_px / 200), 2))});
          opacity: 0.2;
        }}
      }}
      .astronaut-jumper {{
        position: absolute;
        bottom: 52px;
        left: 50%;
        transform: translateX(-50%);
        animation: astronautJump {durasi_detik}s cubic-bezier(0.28, 0.84, 0.42, 1) infinite;
        z-index: 3;
      }}
      .ground-shadow {{
        position: absolute;
        bottom: 48px;
        left: 50%;
        width: 58px;
        height: 11px;
        background: #020617;
        border-radius: 50%;
        animation: shadowScale {durasi_detik}s cubic-bezier(0.28, 0.84, 0.42, 1) infinite;
        z-index: 2;
      }}
      .height-ruler {{
        position: absolute;
        right: 16px;
        bottom: 56px;
        height: 185px;
        border-right: 2px dashed rgba(248, 250, 252, 0.35);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        padding-right: 6px;
        color: rgba(248, 250, 252, 0.7);
        font-size: 10.5px;
      }}
    </style>
    </head>
    <body>
      <div class="sim-box">
        <div class="hud-info">
          <div class="badge-sim">🧑‍🚀 {nama_planet} (g = {g_planet:.2f} m/s²)</div>
          <div class="badge-sim" style="color: #fbbf24;">Lompatan ≈ {tinggi_meter:.2f} m</div>
        </div>

        <svg width="100%" height="100%" viewBox="0 0 500 295" preserveAspectRatio="none" style="position:absolute; top:0; left:0;">
          <circle cx="45" cy="58" r="2" fill="#fef08a"/>
          <circle cx="130" cy="44" r="2.5" fill="#bae6fd"/>
          <circle cx="290" cy="65" r="2" fill="#ffffff"/>
          <circle cx="445" cy="78" r="2" fill="#fde047"/>
          {dekor_svg}
        </svg>

        <div class="atmos-tag">{suasana_label}</div>

        <div class="height-ruler">
          <span>Tinggi</span>
          <span>Sedang</span>
          <span>0 m</span>
        </div>

        <div class="ground-shadow"></div>

        <div class="astronaut-jumper">
          <svg width="86" height="96" viewBox="-65 -135 130 225" xmlns="http://www.w3.org/2000/svg">
            <rect x="-42" y="-20" width="84" height="68" rx="16" fill="#cbd5e1" stroke="#64748b" stroke-width="3"/>
            <rect x="-30" y="45" width="22" height="34" rx="11" fill="#f8fafc" stroke="#94a3b8" stroke-width="3"/>
            <rect x="8" y="45" width="22" height="34" rx="11" fill="#f8fafc" stroke="#94a3b8" stroke-width="3"/>
            <rect x="-33" y="68" width="26" height="13" rx="6" fill="#38bdf8"/>
            <rect x="7" y="68" width="26" height="13" rx="6" fill="#38bdf8"/>
            <rect x="-36" y="-12" width="72" height="62" rx="24" fill="#ffffff" stroke="#cbd5e1" stroke-width="3"/>
            <rect x="-16" y="6" width="32" height="22" rx="5" fill="#e2e8f0" stroke="#94a3b8" stroke-width="2"/>
            <circle cx="-7" cy="17" r="3.5" fill="#ef4444"/>
            <circle cx="4" cy="17" r="3.5" fill="#22c55e"/>
            <path d="M -34 0 Q -62 -24 -52 -46" fill="none" stroke="#ffffff" stroke-width="16" stroke-linecap="round"/>
            <circle cx="-52" cy="-46" r="9" fill="#38bdf8"/>
            <path d="M 34 0 Q 62 -24 52 -46" fill="none" stroke="#ffffff" stroke-width="16" stroke-linecap="round"/>
            <circle cx="52" cy="-46" r="9" fill="#38bdf8"/>
            <circle cx="0" cy="-54" r="45" fill="#ffffff" stroke="#cbd5e1" stroke-width="4"/>
            <line x1="0" y1="-99" x2="0" y2="-117" stroke="#94a3b8" stroke-width="4" stroke-linecap="round"/>
            <circle cx="0" cy="-120" r="6.5" fill="#fbbf24"/>
            <rect x="-32" y="-80" width="64" height="48" rx="22" fill="#1d4ed8" stroke="#38bdf8" stroke-width="2.5"/>
            <circle cx="-12" cy="-54" r="4.5" fill="#ffffff"/>
            <circle cx="12" cy="-54" r="4.5" fill="#ffffff"/>
            <circle cx="-11" cy="-55" r="2" fill="#0f172a"/>
            <circle cx="13" cy="-55" r="2" fill="#0f172a"/>
            <path d="M -6 -44 Q 0 -38 6 -44" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-linecap="round"/>
          </svg>
        </div>
      </div>
    </body>
    </html>
    """

# ---------------------------------------------------------
# 9. ILUSTRASI HALAMAN UTAMA (BERANDA)
# ---------------------------------------------------------
ILUSTRASI_BERANDA = """
<!DOCTYPE html>
<html>
<head>
<style>
  body { margin: 0; padding: 0; background: transparent; display: flex; justify-content: center; overflow: hidden; }
  @keyframes floatSlow {
    0% { transform: translateY(0px) rotate(0deg); }
    50% { transform: translateY(-12px) rotate(2deg); }
    100% { transform: translateY(0px) rotate(0deg); }
  }
  .floating { animation: floatSlow 4.5s ease-in-out infinite; }
</style>
</head>
<body>
<div class="floating">
<svg width="450" height="350" viewBox="0 0 500 400" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="saturnGrad" cx="35%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#fde047"/>
      <stop offset="60%" stop-color="#f59e0b"/>
      <stop offset="100%" stop-color="#b45309"/>
    </radialGradient>
    <radialGradient id="bluePlanet" cx="30%" cy="30%" r="70%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="65%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </radialGradient>
    <linearGradient id="visorGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#1d4ed8"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
  </defs>
  <circle cx="55" cy="60" r="3" fill="#fef08a"/>
  <circle cx="430" cy="55" r="4" fill="#bae6fd"/>
  <circle cx="460" cy="210" r="2.5" fill="#fbcfe8"/>
  <circle cx="40" cy="290" r="3.5" fill="#fde047"/>
  <path d="M 380 95 L 383 105 L 393 108 L 383 111 L 380 121 L 377 111 L 367 108 L 377 105 Z" fill="#fde047"/>
  <circle cx="95" cy="85" r="32" fill="url(#bluePlanet)"/>
  <g transform="translate(385, 295) rotate(-18)">
    <ellipse cx="0" cy="0" rx="75" ry="20" fill="none" stroke="#c084fc" stroke-width="8" opacity="0.7"/>
    <circle cx="0" cy="0" r="42" fill="url(#saturnGrad)"/>
    <path d="M -75 0 A 75 20 0 0 0 75 0" fill="none" stroke="#e879f9" stroke-width="8" stroke-linecap="round"/>
  </g>
  <g transform="translate(245, 200)">
    <path d="M -55 15 Q -110 40 -135 10" fill="none" stroke="#94a3b8" stroke-width="3" stroke-dasharray="6,4"/>
    <rect x="-46" y="-22" width="92" height="72" rx="18" fill="#cbd5e1" stroke="#64748b" stroke-width="3"/>
    <path d="M -25 52 Q -20 75 -15 52 Z" fill="#f97316"/>
    <path d="M 15 52 Q 20 75 25 52 Z" fill="#f97316"/>
    <rect x="-32" y="45" width="24" height="36" rx="12" fill="#f8fafc" stroke="#94a3b8" stroke-width="3"/>
    <rect x="8" y="45" width="24" height="36" rx="12" fill="#f8fafc" stroke="#94a3b8" stroke-width="3"/>
    <rect x="-35" y="70" width="28" height="14" rx="7" fill="#38bdf8"/>
    <rect x="7" y="70" width="28" height="14" rx="7" fill="#38bdf8"/>
    <rect x="-38" y="-12" width="76" height="65" rx="26" fill="#ffffff" stroke="#cbd5e1" stroke-width="3"/>
    <rect x="-18" y="6" width="36" height="24" rx="6" fill="#e2e8f0" stroke="#94a3b8" stroke-width="2"/>
    <circle cx="-8" cy="18" r="4" fill="#ef4444"/>
    <circle cx="4" cy="18" r="4" fill="#22c55e"/>
    <path d="M -36 0 Q -68 -25 -58 -48" fill="none" stroke="#ffffff" stroke-width="18" stroke-linecap="round"/>
    <circle cx="-58" cy="-48" r="10" fill="#38bdf8"/>
    <path d="M 36 4 Q 65 22 55 42" fill="none" stroke="#ffffff" stroke-width="18" stroke-linecap="round"/>
    <circle cx="55" cy="42" r="10" fill="#38bdf8"/>
    <circle cx="0" cy="-55" r="48" fill="#ffffff" stroke="#cbd5e1" stroke-width="4"/>
    <line x1="0" y1="-103" x2="0" y2="-122" stroke="#94a3b8" stroke-width="4" stroke-linecap="round"/>
    <circle cx="0" cy="-125" r="7" fill="#fbbf24"/>
    <rect x="-34" y="-82" width="68" height="52" rx="24" fill="url(#visorGrad)" stroke="#38bdf8" stroke-width="2.5"/>
    <path d="M -22 -70 Q -10 -76 8 -72" fill="none" stroke="#bae6fd" stroke-width="4" stroke-linecap="round" opacity="0.8"/>
    <circle cx="-13" cy="-55" r="5" fill="#ffffff"/>
    <circle cx="13" cy="-55" r="5" fill="#ffffff"/>
    <circle cx="-12" cy="-56" r="2" fill="#0f172a"/>
    <circle cx="14" cy="-56" r="2" fill="#0f172a"/>
    <path d="M -6 -45 Q 0 -39 6 -45" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-linecap="round"/>
  </g>
</svg>
</div>
</body>
</html>
"""

# ---------------------------------------------------------
# 10. HALAMAN 1: BERANDA UTAMA (MODE SISWA)
# ---------------------------------------------------------
if st.session_state.halaman == "beranda":
    kol_info_akun, kol_logout = st.columns([6.3, 1.5])
    with kol_info_akun:
        kelas_aktif_str = st.session_state.student_class["class_name"] if st.session_state.student_class else "-"
        kode_aktif_str = st.session_state.student_class["class_code"] if st.session_state.student_class else "-"
        st.caption(f"🧑‍🚀 Login sebagai **{user_aktif['full_name']}** | 🏫 Kelas: **{kelas_aktif_str}** (Kode: `{kode_aktif_str}`)")
    with kol_logout:
        if st.button("🚪 Keluar Akun", key="logout_beranda_siswa", use_container_width=True):
            keluar_akun()
            st.rerun()

    st.write("")
    col_kiri, col_kanan = st.columns([1.25, 1], gap="large")

    with col_kiri:
        st.markdown('<div class="hero-badge">🌌 FISIKA KOMPUTASI INTERAKTIF</div>', unsafe_allow_html=True)
        st.markdown('<h1 class="hero-title">Gravity Adventure</h1>', unsafe_allow_html=True)
        st.markdown(
            f'<p class="hero-subtitle">'
            f'Selamat bertugas, <b>{user_aktif["full_name"]}</b>!<br>'
            f'Jelajahi 6 pos planet di Tata Surya, uji gaya berat benda (<b>W = m × g</b>), '
            f'amati animasi lompatan astronaut, dan kumpulkan <b>6 Bintang Misi (⭐)</b>!'
            f'</p>',
            unsafe_allow_html=True
        )

        st.write("")
        if st.button("🚀 Mulai Space Mission: Gravity Explorer", use_container_width=True):
            st.session_state.halaman = "misi_explorer"
            st.rerun()
        if st.button("📚 Materi Fisika", use_container_width=True):
            st.session_state.halaman = "materi_fisika"
            st.rerun()
        if st.button("📝 Kuis Latihan Akhir Siswa", use_container_width=True):
            st.session_state.halaman = "kuis_akhir"
            st.rerun()

    with col_kanan:
        components.html(ILUSTRASI_BERANDA, height=360)

    st.write("")
    f1, f2, f3, f4 = st.columns(4, gap="medium")
    with f1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🚀</div>
            <div class="feature-title">6 Pos Misi Planet</div>
            <div class="feature-desc">Petualangan bertahap dari Bumi, Bulan, Mars, Merkurius, Saturnus hingga Jupiter.</div>
        </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🧑‍🚀</div>
            <div class="feature-title">Simulasi Lompatan</div>
            <div class="feature-desc">Animasi gerakan astronaut melompat yang berubah sesuai nilai gravitasi planet.</div>
        </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">⚖️</div>
            <div class="feature-title">Kalkulator & Grafik</div>
            <div class="feature-desc">Hitung gaya berat W = m × g dan bandingkan seluruh planet secara visual.</div>
        </div>
        """, unsafe_allow_html=True)
    with f4:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">⭐</div>
            <div class="feature-title">Tantangan & Bintang</div>
            <div class="feature-desc">Selesaikan misi sains di tiap planet untuk mengumpulkan bintang & sertifikat.</div>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------
# 11. HALAMAN 2: SPACE MISSION: GRAVITY EXPLORER (FITUR UTAMA)
# ---------------------------------------------------------
elif st.session_state.halaman == "misi_explorer":
    jumlah_bintang = len(st.session_state.misi_selesai)
    total_pos = len(URUTAN_MISI)

    nav1, nav2, nav3, nav4 = st.columns([1.0, 1.8, 1.3, 1.3])
    with nav1:
        if st.button("⬅️ Beranda", use_container_width=True):
            st.session_state.halaman = "beranda"
            st.rerun()
    with nav3:
        if st.button("📝 Kuis Akhir", use_container_width=True):
            st.session_state.halaman = "kuis_akhir"
            st.rerun()
    with nav4:
        if st.button("🏆 Rekap & Sertifikat", use_container_width=True):
            st.session_state.halaman = "sertifikat"
            st.rerun()

    bintang_visual = "⭐" * jumlah_bintang + "☆" * (total_pos - jumlah_bintang)
    st.markdown(f"""
    <div class="mission-hud">
        <div>
            <span style="color:#94a3b8; font-size:0.9rem;">ASTRONAUT BERTUGAS</span><br>
            <span style="font-family:'Fredoka',sans-serif; font-size:1.3rem; color:#f8fafc;">🧑‍🚀 {st.session_state.nama_kadet} ({st.session_state.kelas_siswa})</span>
        </div>
        <div style="text-align:center;">
            <span style="color:#94a3b8; font-size:0.9rem;">KOLEKSI BINTANG MISI ({jumlah_bintang}/{total_pos})</span><br>
            <span style="font-size:1.35rem; letter-spacing:3px;">{bintang_visual}</span>
        </div>
        <div class="hud-pill">
            Pos Aktif: {st.session_state.planet_aktif} (Pos {PLANET_DATA[st.session_state.planet_aktif]['pos']}/6)
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### 🗺️ Peta Jalur Ekspedisi Tata Surya (Klik Pos Planet untuk Mendarat):")
    kolom_peta = st.columns(6, gap="small")
    for idx, nama_p in enumerate(URUTAN_MISI):
        sudah_selesai = nama_p in st.session_state.misi_selesai
        sedang_aktif = nama_p == st.session_state.planet_aktif
        ikon_status = "⭐" if sudah_selesai else ("🚀" if sedang_aktif else "🪐")
        label_tombol = f"{ikon_status} {idx + 1}. {nama_p}"

        with kolom_peta[idx]:
            if st.button(label_tombol, key=f"peta_{nama_p}", use_container_width=True):
                st.session_state.planet_aktif = nama_p
                st.rerun()

    st.write("")

    planet_pilihan = st.session_state.planet_aktif
    info = PLANET_DATA[planet_pilihan]
    g_planet = info["g"]
    misi_tuntas = planet_pilihan in st.session_state.misi_selesai

    col_kiri, col_kanan = st.columns([1, 1.9], gap="large")

    with col_kiri:
        status_badge = "✅ MISI SELESAI (⭐)" if misi_tuntas else "🎯 MISI BELUM SELESAI"
        st.markdown(f"""
        <div class="planet-card" style="border-color: {info['warna_badge']};">
            <div style="font-size:0.85rem; font-weight:700; color:#fbbf24; margin-bottom:6px;">{status_badge}</div>
            <div>{info['svg']}</div>
            <div class="planet-name">{planet_pilihan}</div>
            <div class="planet-nickname">{info['julukan']}</div>
            <div class="gravity-pill" style="border-color: {info['warna_badge']}; color: {info['warna_badge']};">Gravitasi (g) = {g_planet:.2f} m/s²</div>
        </div>
        """, unsafe_allow_html=True)

        daftar_fakta_html = "".join([f"<li style='margin-bottom:6px;'>{item}</li>" for item in info["fakta_ekstra"]])
        st.markdown(f"""
        <div class="calc-panel" style="padding:16px 18px; margin-top:12px; border-color:{info['warna_badge']};">
            <h4 style="color:{info['warna_badge']}; margin-top:0; margin-bottom:6px;">🔭 Data & Fakta Unik {planet_pilihan}</h4>
            <p style="color:#e2e8f0; font-size:0.92rem; margin-bottom:8px;">{info['fakta']}</p>
            <ul style="color:#cbd5e1; font-size:0.88rem; padding-left:18px; margin-bottom:0;">
                {daftar_fakta_html}
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col_kanan:
        st.markdown(
            f'<h2 class="hero-title" style="font-size:2.05rem; margin-bottom:4px;">'
            f'🧪 Laboratorium Simulasi Gravitasi: {planet_pilihan}</h2>',
            unsafe_allow_html=True
        )

        sub_calc, sub_anim = st.columns([1.15, 1], gap="medium")

        with sub_calc:
            preset_objek = st.selectbox(
                "🎒 Pilih Preset Benda / Atur Manual:",
                options=[
                    "Custom (Atur Sendiri)",
                    "Ransel Oksigen (20 kg)",
                    "Astronaut Standar (60 kg)",
                    "Astronaut + Peralatan (70 kg)",
                    "Robot Rover Penjelajah (100 kg)"
                ]
            )
            nilai_default = 60.0
            if "20 kg" in preset_objek:
                nilai_default = 20.0
            elif "60 kg" in preset_objek:
                nilai_default = 60.0
            elif "70 kg" in preset_objek:
                nilai_default = 70.0
            elif "100 kg" in preset_objek:
                nilai_default = 100.0

            massa_kg = st.number_input(
                "⚖️ Masukkan Massa Benda (kg):",
                min_value=0.1,
                max_value=100000.0,
                value=nilai_default,
                step=5.0,
                key=f"massa_input_{planet_pilihan}"
            )

            berat_newton = massa_kg * g_planet
            berat_bumi = massa_kg * 9.81
            rasio_bumi = berat_newton / berat_bumi

            c1, c2 = st.columns(2, gap="small")
            with c1:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Massa Tetap (m)</div>
                    <div class="metric-value" style="color:#4ade80;">{massa_kg:.1f} kg</div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                <div class="metric-box" style="border-color:#fbbf24;">
                    <div class="metric-label">Gaya Berat (W)</div>
                    <div class="metric-value" style="color:#fbbf24;">{berat_newton:.2f} N</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="formula-banner">
                <b>W = m × g</b> = {massa_kg:.1f} kg × {g_planet:.2f} m/s² = <b>{berat_newton:.2f} N</b><br>
                <span style="font-size:0.88rem; color:#cbd5e1;">({rasio_bumi:.2f}× beratnya di Bumi)</span>
            </div>
            """, unsafe_allow_html=True)

        with sub_anim:
            html_lompat = buat_animasi_lompatan_astronaut(
                nama_planet=planet_pilihan,
                g_planet=g_planet,
                warna_tanah=info["warna_tanah"],
                warna_langit=info["warna_langit"],
                warna_aksen=info["warna_badge"],
                suasana_label=info["suasana_label"],
                dekor_svg=info["dekor_svg"]
            )
            components.html(html_lompat, height=305)

        st.write("")

        st.markdown("### 📡 Catatan Radio Kapten Astro: Massa vs. Berat")
        st.caption("Pilih topik di bawah ini untuk membaca penjelasan singkat yang terhubung dengan simulasi:")

        topik_planet = info["topik_materi"]
        kunci_urutan = ["massa", "berat", "beda"]
        opsi_label = [topik_planet[k]["tab"] for k in kunci_urutan]
        indeks_aktif = kunci_urutan.index(st.session_state.mode_materi) if st.session_state.mode_materi in kunci_urutan else 0

        pilihan_topik_label = st.radio(
            label="Topik Catatan Radio Massa & Berat:",
            options=opsi_label,
            index=indeks_aktif,
            horizontal=True,
            key=f"radio_topik_{planet_pilihan}",
            label_visibility="collapsed"
        )

        terpilih_key = kunci_urutan[opsi_label.index(pilihan_topik_label)]
        st.session_state.mode_materi = terpilih_key
        data_topik = topik_planet[terpilih_key]

        isi_terformat = data_topik["isi"].format(
            massa_kg=massa_kg,
            berat_newton=berat_newton,
            berat_bumi=berat_bumi,
            rasio_bumi=rasio_bumi
        )
        judul_terformat = data_topik["judul"].format(massa_kg=massa_kg)

        st.markdown(f"""
        <div class="materi-box" style="border: 1.5px solid {data_topik['warna']};">
            <div style="font-family:'Fredoka',sans-serif; font-size:1.15rem; color:{data_topik['warna']}; margin-bottom:6px;">
                {judul_terformat}
            </div>
            <p style="color:#f8fafc; margin:0; line-height:1.6;">
                {isi_terformat}
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown(f"""
        <div class="calc-panel" style="border-color:#fbbf24; background:linear-gradient(135deg, rgba(30,41,59,0.9), rgba(49,46,129,0.75));">
            <h3 style="color:#fbbf24; margin-top:0; margin-bottom:6px;">🎯 {info['misi_judul']}</h3>
            <p style="color:#f8fafc; font-size:0.98rem; margin-bottom:8px;">{info['misi_deskripsi']}</p>
            <div style="font-weight:700; color:#7dd3fc; font-size:1.02rem;">❓ {info['misi_pertanyaan']}</div>
        </div>
        """, unsafe_allow_html=True)

        jawaban_misi = st.radio(
            label=f"Pilih jawaban misi {planet_pilihan}:",
            options=info["misi_pilihan"],
            key=f"radio_misi_{planet_pilihan}",
            index=None,
            label_visibility="collapsed"
        )

        col_btn_misi, col_btn_lanjut = st.columns(2, gap="medium")
        with col_btn_misi:
            if st.button(f"⭐ Kirim Laporan Misi {planet_pilihan}", key=f"submit_misi_{planet_pilihan}", use_container_width=True):
                if jawaban_misi is None:
                    st.markdown(
                        '<div class="calc-panel" style="border:1.5px solid #fbbf24; background:#1e293b; color:#fde047; margin-top:10px;">'
                        '⚠️ <b>Pilih salah satu jawaban terlebih dahulu</b> sebelum mengirim laporan misi!'
                        '</div>',
                        unsafe_allow_html=True
                    )
                elif jawaban_misi == info["misi_jawaban"]:
                    st.session_state.misi_selesai.add(planet_pilihan)
                    st.balloons()
                    st.markdown(
                        f'<div class="calc-panel" style="border:2px solid #4ade80; background:#052e16; color:#f8fafc; margin-top:10px;">'
                        f'<div style="color:#4ade80; font-weight:800; font-size:1.05rem; margin-bottom:4px;">🎉 MISI BERHASIL! +1 Bintang (⭐) diraih!</div>'
                        f'<div style="color:#f8fafc;">{info["misi_penjelasan"]}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        '<div class="calc-panel" style="border:2px solid #f87171; background:#450a0a; color:#f8fafc; margin-top:10px;">'
                        '<div style="color:#fca5a5; font-weight:800; font-size:1.05rem; margin-bottom:4px;">❌ Jawaban belum tepat.</div>'
                        '<div style="color:#f8fafc;">Coba gunakan kalkulator simulasi di atas untuk menghitung ulang, lalu coba lagi!</div>'
                        '</div>',
                        unsafe_allow_html=True
                    )

        indeks_sekarang = URUTAN_MISI.index(planet_pilihan)
        with col_btn_lanjut:
            if indeks_sekarang < len(URUTAN_MISI) - 1:
                planet_berikutnya = URUTAN_MISI[indeks_sekarang + 1]
                if st.button(f"🚀 Terbang ke Pos Berikutnya ({planet_berikutnya})", key=f"next_{planet_pilihan}", use_container_width=True):
                    st.session_state.planet_aktif = planet_berikutnya
                    st.rerun()
            else:
                if st.button("🏆 Lihat Sertifikat Kelulusan Misi", key="finish_all", use_container_width=True):
                    st.session_state.halaman = "sertifikat"
                    st.rerun()

    st.write("")
    st.markdown("---")
    st.markdown(
        f'<h3 class="hero-title" style="font-size:1.75rem; margin-bottom:4px;">'
        f'📊 Grafik Perbandingan Berat Benda ({massa_kg:.1f} kg) di Seluruh Pos Planet</h3>',
        unsafe_allow_html=True
    )

    daftar_banding = []
    for nama_p in URUTAN_MISI:
        data_p = PLANET_DATA[nama_p]
        daftar_banding.append({
            "Planet": nama_p,
            "Gravitasi (m/s²)": data_p["g"],
            "Berat (N)": massa_kg * data_p["g"],
            "Warna": data_p["warna_badge"]
        })
    df_banding = pd.DataFrame(daftar_banding)

    col_grafik, col_tabel = st.columns([1.65, 1], gap="large")
    with col_grafik:
        fig, ax = plt.subplots(figsize=(8.5, 4.2))
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("#0f172a")

        bars = ax.bar(
            df_banding["Planet"],
            df_banding["Berat (N)"],
            color=df_banding["Warna"].tolist(),
            edgecolor=["#ffffff" if p == planet_pilihan else "none" for p in df_banding["Planet"]],
            linewidth=[2.5 if p == planet_pilihan else 0 for p in df_banding["Planet"]],
            width=0.55,
            zorder=3
        )

        maks_berat = df_banding["Berat (N)"].max()
        ax.set_ylim(0, maks_berat * 1.18)
        for bar in bars:
            tinggi = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                tinggi + (maks_berat * 0.025),
                f"{tinggi:.1f} N",
                ha="center",
                va="bottom",
                color="#f8fafc",
                fontsize=9.5,
                fontweight="bold"
            )

        ax.set_title(
            f"Perbandingan Gaya Berat (W) untuk Massa Tetap m = {massa_kg:.1f} kg",
            color="#f8fafc",
            fontsize=12,
            fontweight="bold",
            pad=12
        )
        ax.set_ylabel("Berat Benda (Newton)", color="#cbd5e1", fontsize=10, fontweight="bold")
        ax.tick_params(axis="x", colors="#f8fafc", labelsize=10)
        ax.tick_params(axis="y", colors="#94a3b8", labelsize=9.5)
        ax.grid(axis="y", linestyle="--", alpha=0.2, color="#94a3b8", zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#475569")
        ax.spines["bottom"].set_color("#475569")

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with col_tabel:
        st.markdown("#### 📋 Tabel Data Komputasi")
        st.dataframe(
            df_banding[["Planet", "Gravitasi (m/s²)", "Berat (N)"]].style.format({
                "Gravitasi (m/s²)": "{:.2f}",
                "Berat (N)": "{:.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

# ---------------------------------------------------------
# 12. HALAMAN 3: REKAP BINTANG & SERTIFIKAT KELULUSAN MISI
# ---------------------------------------------------------
elif st.session_state.halaman == "sertifikat":
    nav1, _, nav2 = st.columns([1.3, 2.2, 1.5])
    with nav1:
        if st.button("⬅️ Kembali ke Misi Planet", use_container_width=True):
            st.session_state.halaman = "misi_explorer"
            st.rerun()
    with nav2:
        if st.button("🏠 Halaman Utama", use_container_width=True):
            st.session_state.halaman = "beranda"
            st.rerun()

    jumlah_bintang = len(st.session_state.misi_selesai)
    total_pos = len(URUTAN_MISI)

    if jumlah_bintang == total_pos:
        pangkat = "🏆 Komandan Utama Tata Surya"
        st.balloons()
    elif jumlah_bintang >= 3:
        pangkat = "🚀 Penjelajah Antarplanet Senior"
    else:
        pangkat = "🧑‍🚀 Kadet Ruang Angkasa"

    _, col_cert, _ = st.columns([0.4, 2.2, 0.4])
    with col_cert:
        bintang_str = "⭐ " * jumlah_bintang + "☆ " * (total_pos - jumlah_bintang)
        st.markdown(f"""
        <div class="calc-panel" style="border: 2.5px solid #fbbf24; text-align: center; padding: 34px 28px; margin-top: 12px;">
            <div class="hero-badge" style="border-color:#fbbf24; color:#fde047;">SERTIFIKAT PENJELAJAH GRAVITASI</div>
            <h1 class="hero-title" style="font-size: 2.5rem; margin-bottom: 6px;">Space Mission: Gravity Explorer</h1>
            <p style="color: #cbd5e1; font-size: 1.05rem;">Diberikan kepada Astronaut:</p>
            <h2 style="font-family: 'Fredoka', sans-serif; font-size: 2.2rem; color: #38bdf8; margin: 6px 0;">
                🧑‍🚀 {st.session_state.nama_kadet} ({st.session_state.kelas_siswa})
            </h2>
            <p style="color: #e2e8f0; font-size: 1.05rem; margin-top: 12px;">
                Telah berhasil menyelesaikan <b>{jumlah_bintang} dari {total_pos} Misi Planet</b> dan meraih gelar:
            </p>
            <div style="font-family: 'Fredoka', sans-serif; font-size: 1.65rem; color: #fbbf24; margin: 10px 0;">
                {pangkat}
            </div>
            <div style="font-size: 2rem; margin: 14px 0;">{bintang_str}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📋 Status Penyelesaian Misi Tiap Planet")
        for nama_p in URUTAN_MISI:
            if nama_p in st.session_state.misi_selesai:
                st.success(f"⭐ **{nama_p}** (g = {PLANET_DATA[nama_p]['g']:.2f} m/s²) — Misi Selesai!")
            else:
                st.warning(f"☆ **{nama_p}** (g = {PLANET_DATA[nama_p]['g']:.2f} m/s²) — Belum diselesaikan. Kembali ke pos ini untuk meraih bintang!")

        st.write("")
        if st.button("📝 Kerjakan Kuis Latihan Akhir Siswa", use_container_width=True):
            st.session_state.halaman = "kuis_akhir"
            st.rerun()
        nama_file_slug = st.session_state.nama_kadet.lower().replace(" ", "_")
        st.download_button(
            label="📥 Unduh Rekap Hasil Belajar (.txt)",
            data=buat_ringkasan_hasil_belajar(),
            file_name=f"rekap_gravity_adventure_{nama_file_slug}.txt",
            mime="text/plain",
            use_container_width=True
        )
        word_bytes = buat_rekap_word_bytes()
        if word_bytes is not None:
            st.download_button(
                label="📄 Unduh Rekap Word (.docx)",
                data=word_bytes,
                file_name=f"rekap_gravity_adventure_{nama_file_slug}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
                key="dl_word_sertifikat"
            )
        pdf_bytes = buat_rekap_pdf_bytes()
        if pdf_bytes is not None:
            st.download_button(
                label="📕 Unduh Rekap PDF (.pdf)",
                data=pdf_bytes,
                file_name=f"rekap_gravity_adventure_{nama_file_slug}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="dl_pdf_sertifikat"
            )

# ---------------------------------------------------------
# 13. HALAMAN 4: KUIS LATIHAN AKHIR SISWA
# ---------------------------------------------------------
elif st.session_state.halaman == "kuis_akhir":
    nav1, _, nav2, nav3 = st.columns([1.1, 1.6, 1.3, 1.3])
    with nav1:
        if st.button("⬅️ Kembali ke Misi", use_container_width=True):
            st.session_state.halaman = "misi_explorer"
            st.rerun()
    with nav2:
        if st.button("🏆 Sertifikat", use_container_width=True):
            st.session_state.halaman = "sertifikat"
            st.rerun()
    with nav3:
        if st.button("🏠 Beranda", use_container_width=True):
            st.session_state.halaman = "beranda"
            st.rerun()

    st.markdown('<div class="hero-badge">📝 EVALUASI PEMAHAMAN SISWA</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="hero-title" style="font-size:2.35rem; margin-bottom:4px;">Kuis Latihan Akhir: Massa, Gravitasi & Berat</h1>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="hero-subtitle" style="font-size:1rem;">'
        f'Jawab seluruh soal di bawah ini dengan teliti, <b>{st.session_state.nama_kadet}</b>! '
        f'Setelah menekan tombol penilaian, skor akhir serta umpan balik benar atau salah akan ditampilkan.</p>',
        unsafe_allow_html=True
    )

    jawaban_siswa = {}
    for soal in BANK_SOAL_KUIS:
        st.markdown(f"""
        <div class="calc-panel" style="padding:16px 20px; margin-bottom:10px;">
            <div style="font-family:'Fredoka',sans-serif; font-size:1.12rem; color:#7dd3fc;">
                {soal['no']}. {soal['pertanyaan']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        jawaban_siswa[soal["no"]] = st.radio(
            label=f"Pilihan jawaban soal nomor {soal['no']}",
            options=soal["pilihan"],
            key=f"kuis_akhir_soal_{soal['no']}",
            index=None,
            label_visibility="collapsed"
        )
        st.write("")

    col_nilai, col_reset = st.columns([1.6, 1], gap="medium")
    with col_nilai:
        if st.button("✅ Periksa Jawaban & Hitung Skor", use_container_width=True):
            if any(jawaban_siswa[s["no"]] is None for s in BANK_SOAL_KUIS):
                st.warning("Harap pilih jawaban untuk semua soal terlebih dahulu sebelum menilai kuis!")
            else:
                jumlah_benar = 0
                hasil_per_soal = []
                for soal in BANK_SOAL_KUIS:
                    dipilih = jawaban_siswa[soal["no"]]
                    benar = dipilih == soal["jawaban"]
                    if benar:
                        jumlah_benar += 1
                    hasil_per_soal.append({
                        "no": soal["no"],
                        "pertanyaan": soal["pertanyaan"],
                        "dipilih": dipilih,
                        "kunci": soal["jawaban"],
                        "benar": benar,
                        "pembahasan": soal["pembahasan"]
                    })
                st.session_state.skor_kuis = (jumlah_benar / len(BANK_SOAL_KUIS)) * 100
                st.session_state.detail_kuis = hasil_per_soal

                # Simpan skor otomatis ke Supabase untuk kelas siswa yang aktif
                kelas_siswa_aktif = st.session_state.student_class
                if kelas_siswa_aktif and kelas_siswa_aktif.get("id"):
                    ok_simpan, pesan_simpan = simpan_hasil_kuis_siswa(
                        access_token=user_aktif["access_token"],
                        student_id=user_aktif["user_id"],
                        class_id=kelas_siswa_aktif["id"],
                        score=st.session_state.skor_kuis,
                        correct_count=jumlah_benar,
                        total_questions=len(BANK_SOAL_KUIS)
                    )
                    st.session_state.status_simpan_kuis = (ok_simpan, pesan_simpan)
                else:
                    st.session_state.status_simpan_kuis = (
                        False,
                        "Data kelas siswa belum terdeteksi di sesi ini. Coba keluar akun lalu masuk kembali."
                    )

                if jumlah_benar == len(BANK_SOAL_KUIS):
                    st.balloons()
                st.rerun()

    with col_reset:
        if st.button("🔄 Ulangi Kuis dari Awal", use_container_width=True):
            for soal in BANK_SOAL_KUIS:
                kunci_widget = f"kuis_akhir_soal_{soal['no']}"
                if kunci_widget in st.session_state:
                    del st.session_state[kunci_widget]
            st.session_state.skor_kuis = None
            st.session_state.detail_kuis = []
            st.rerun()

    if st.session_state.skor_kuis is not None:
        skor_akhir = st.session_state.skor_kuis
        total_benar = sum(1 for item in st.session_state.detail_kuis if item["benar"])
        total_soal = len(BANK_SOAL_KUIS)

        if skor_akhir >= 80:
            catatan_skor = "Luar biasa! Pemahamanmu tentang massa, gravitasi, dan gaya berat sudah sangat mantap."
        elif skor_akhir >= 60:
            catatan_skor = "Bagus! Tinjau kembali umpan balik pada soal yang masih keliru agar makin paham."
        else:
            catatan_skor = "Tetap semangat! Coba ulangi simulasi di tiap planet dan perhatikan hubungan W = m × g."

        st.write("")
        st.markdown(f"""
        <div class="calc-panel" style="border:2px solid #fbbf24; text-align:center; padding:22px;">
            <div style="color:#cbd5e1; font-size:0.98rem;">SKOR LATIHAN AKHIR SISWA</div>
            <div style="font-family:'Fredoka',sans-serif; font-size:2.6rem; color:#fbbf24; margin:4px 0;">
                {skor_akhir:.0f} / 100
            </div>
            <div style="color:#38bdf8; font-weight:700; font-size:1.05rem;">
                Benar {total_benar} dari {total_soal} soal
            </div>
            <p style="color:#e2e8f0; margin-top:8px; margin-bottom:0;">{catatan_skor}</p>
        </div>
        """, unsafe_allow_html=True)

        if "status_simpan_kuis" in st.session_state and st.session_state.status_simpan_kuis:
            ok_s, msg_s = st.session_state.status_simpan_kuis
            if ok_s:
                st.success(f"☁️ {msg_s}")
            else:
                st.warning(f"⚠️ {msg_s}")

        riwayat_nilai = ambil_riwayat_nilai_siswa(user_aktif["access_token"], user_aktif["user_id"])
        if riwayat_nilai:
            st.markdown("### 🕒 Riwayat Nilai Kuis Tersimpan Anda")
            st.dataframe(pd.DataFrame(riwayat_nilai), use_container_width=True, hide_index=True)

        st.markdown("### 📋 Umpan Balik & Pembahasan Tiap Soal")
        for item in st.session_state.detail_kuis:
            if item["benar"]:
                st.success(
                    f"**Soal {item['no']} — BENAR!** ({item['pertanyaan']})\n\n"
                    f"• Jawabanmu: **{item['dipilih']}**\n"
                    f"• Pembahasan: {item['pembahasan']}"
                )
            else:
                st.error(
                    f"**Soal {item['no']} — SALAH.** ({item['pertanyaan']})\n\n"
                    f"• Jawabanmu: **{item['dipilih']}**\n"
                    f"• Kunci Jawaban: **{item['kunci']}**\n"
                    f"• Pembahasan: {item['pembahasan']}"
                )

        st.write("")
        nama_file_slug = st.session_state.nama_kadet.lower().replace(" ", "_")
        st.download_button(
            label="📥 Unduh Rekap Hasil Belajar & Skor Kuis (.txt)",
            data=buat_ringkasan_hasil_belajar(),
            file_name=f"rekap_kuis_{nama_file_slug}.txt",
            mime="text/plain",
            use_container_width=True
        )
        word_bytes_kuis = buat_rekap_word_bytes()
        if word_bytes_kuis is not None:
            st.download_button(
                label="📄 Unduh Rekap Kuis Word (.docx)",
                data=word_bytes_kuis,
                file_name=f"rekap_kuis_{nama_file_slug}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
                key="dl_word_kuis"
            )
        pdf_bytes_kuis = buat_rekap_pdf_bytes()
        if pdf_bytes_kuis is not None:
            st.download_button(
                label="📕 Unduh Rekap Kuis PDF (.pdf)",
                data=pdf_bytes_kuis,
                file_name=f"rekap_kuis_{nama_file_slug}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="dl_pdf_kuis"
            )

# ---------------------------------------------------------
# 14. HALAMAN 5: MATERI FISIKA (MASSA, GRAVITASI & BERAT)
# ---------------------------------------------------------
elif st.session_state.halaman == "materi_fisika":
    nav1, nav2, nav3, nav4 = st.columns([1.1, 1.3, 1.3, 1.3])
    with nav1:
        if st.button("⬅️ Beranda", use_container_width=True):
            st.session_state.halaman = "beranda"
            st.rerun()
    with nav2:
        if st.button("🚀 Ruang Misi", use_container_width=True):
            st.session_state.halaman = "misi_explorer"
            st.rerun()
    with nav3:
        if st.button("📝 Kuis Akhir", use_container_width=True):
            st.session_state.halaman = "kuis_akhir"
            st.rerun()
    with nav4:
        if st.button("🏆 Sertifikat", use_container_width=True):
            st.session_state.halaman = "sertifikat"
            st.rerun()

    st.markdown('<div class="hero-badge">📚 PUSAT BELAJAR FISIKA SMP</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="hero-title" style="font-size:2.35rem; margin-bottom:4px;">Materi Fisika: Massa, Gravitasi &amp; Berat Benda</h1>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="hero-subtitle" style="font-size:1rem;">'
        f'Halo <b>{st.session_state.nama_kadet}</b>! Pilih bagian materi di bawah ini untuk mempelajari konsep dasar '
        f'sebelum atau sesudah menjelajahi planet dan mengerjakan kuis latihan.</p>',
        unsafe_allow_html=True
    )

    daftar_bagian_materi = [
        ("massa", "1. Pengertian Massa"),
        ("gravitasi", "2. Gaya Gravitasi"),
        ("berat", "3. Berat Benda"),
        ("perbedaan", "4. Massa vs Berat"),
        ("planet", "5. Gravitasi Planet"),
        ("contoh", "6. Contoh Soal")
    ]

    st.markdown("#### 🧭 Navigasi Bagian Materi Fisika")
    kol_nav_materi = st.columns(6, gap="small")
    for idx, (kode_bagian, label_bagian) in enumerate(daftar_bagian_materi):
        aktif = st.session_state.topik_materi_fisika == kode_bagian
        teks_btn = f"✅ {label_bagian}" if aktif else label_bagian
        with kol_nav_materi[idx]:
            if st.button(teks_btn, key=f"nav_materi_{kode_bagian}", use_container_width=True):
                st.session_state.topik_materi_fisika = kode_bagian
                st.rerun()

    st.write("")
    bagian_aktif = st.session_state.topik_materi_fisika

    ilustrasi_materi_svg = """
    <div style="text-align:center; padding:8px 0;">
      <svg width="260" height="145" viewBox="0 0 260 145" xmlns="http://www.w3.org/2000/svg">
        <circle cx="38" cy="34" r="18" fill="#38bdf8" opacity="0.9"/>
        <circle cx="222" cy="38" r="22" fill="#f97316" opacity="0.9"/>
        <ellipse cx="222" cy="38" rx="34" ry="8" fill="none" stroke="#facc15" stroke-width="3" transform="rotate(-15 222 38)"/>
        <g transform="translate(130, 82)">
          <circle cx="0" cy="-22" r="18" fill="#ffffff" stroke="#94a3b8" stroke-width="2.5"/>
          <rect x="-12" y="-32" width="24" height="17" rx="8" fill="#1d4ed8"/>
          <rect x="-14" y="-3" width="28" height="28" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2.5"/>
          <line x1="-14" y1="5" x2="-26" y2="-6" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>
          <line x1="14" y1="5" x2="26" y2="-6" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>
          <line x1="-7" y1="25" x2="-10" y2="42" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>
          <line x1="7" y1="25" x2="10" y2="42" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>
        </g>
      </svg>
    </div>
    """

    if bagian_aktif == "massa":
        c_kiri, c_kanan = st.columns([1.55, 1], gap="large")
        with c_kiri:
            st.markdown("""
            <div class="calc-panel" style="border-color:#4ade80;">
                <h3 style="color:#4ade80; margin-top:0;">1. Pengertian Massa</h3>
                <p style="color:#f8fafc; line-height:1.65;">
                    <b>Massa</b> adalah banyaknya <b>materi (zat)</b> yang terkandung di dalam suatu benda.
                    Semakin banyak materi penyusun suatu benda, semakin besar pula massanya.
                </p>
                <ul style="color:#e2e8f0; line-height:1.65;">
                    <li><b>Satuan SI:</b> Kilogram (<b>kg</b>). Satuan lain yang sering dipakai antara lain gram (g) dan miligram (mg).</li>
                    <li><b>Sifat utama:</b> Massa bersifat <b>tetap (konstan)</b> di mana pun benda berada—di Bumi, di Bulan, di Jupiter, bahkan di ruang hampa.</li>
                    <li><b>Alat ukur:</b> Neraca lengan atau timbangan kesetimbangan (membandingkan dengan massa standar).</li>
                </ul>
                <div class="formula-banner" style="border-color:#4ade80;">
                    <b>Contoh Kehidupan Sehari-hari:</b><br>
                    Sekantong beras bermassa <b>5 kg</b> di rumahmu di Bumi tetap memiliki massa <b>5 kg</b> saat dibawa ke puncak gunung maupun ke Bulan, karena jumlah butir beras di dalamnya tidak berubah.
                </div>
            </div>
            """, unsafe_allow_html=True)
        with c_kanan:
            st.markdown(
                f'<div class="calc-panel" style="text-align:center;">'
                f'<h4 style="color:#7dd3fc; margin-top:0;">🧑‍🚀 Materi Tetap di Setiap Pos</h4>'
                f'{ilustrasi_materi_svg}'
                f'<p style="color:#cbd5e1; font-size:0.92rem; margin-bottom:0;">'
                f'Jumlah materi pada tubuh astronaut tidak berkurang hanya karena ia melayang di luar angkasa.'
                f'</p>'
                f'</div>',
                unsafe_allow_html=True
            )

    elif bagian_aktif == "gravitasi":
        st.markdown("""
        <div class="calc-panel" style="border-color:#38bdf8;">
            <h3 style="color:#38bdf8; margin-top:0;">2. Pengertian Gaya Gravitasi</h3>
            <p style="color:#f8fafc; line-height:1.65;">
                <b>Gaya gravitasi</b> adalah gaya tarik-menarik yang dimiliki oleh benda-benda yang mempunyai massa.
                Dalam konteks tata surya, planet memiliki massa yang sangat besar sehingga mampu menarik benda-benda di sekitarnya ke arah pusat planet.
            </p>
            <ul style="color:#e2e8f0; line-height:1.65;">
                <li><b>Percepatan gravitasi (g):</b> Menunjukkan seberapa kuat tarikan gravitasi suatu planet memberikan percepatan pada benda yang jatuh bebas, bersatuan <b>m/s²</b> (atau <b>N/kg</b>).</li>
                <li><b>Arah gaya:</b> Selalu mengarah ke pusat planet/benda langit tersebut.</li>
                <li><b>Faktor yang memengaruhi g planet:</b> Massa planet dan jari-jari (ukuran) planet tersebut.</li>
            </ul>
            <div class="formula-banner">
                <b>Contoh Kehidupan Sehari-hari:</b><br>
                Buah mangga jatuh ke tanah, air sungai mengalir dari tempat tinggi ke tempat rendah, dan Bulan tetap mengorbit Bumi karena adanya gaya gravitasi.
            </div>
        </div>
        """, unsafe_allow_html=True)

    elif bagian_aktif == "berat":
        st.markdown("""
        <div class="calc-panel" style="border-color:#fbbf24;">
            <h3 style="color:#fbbf24; margin-top:0;">3. Pengertian Berat Benda</h3>
            <p style="color:#f8fafc; line-height:1.65;">
                <b>Berat benda (W)</b> adalah <b>gaya tarik gravitasi</b> yang bekerja pada suatu benda bermassa <b>m</b>.
                Karena merupakan gaya, berat memiliki arah (menuju pusat gravitasi) dan bersatuan <b>Newton (N)</b>.
            </p>
            <div class="formula-banner" style="border-color:#fbbf24;">
                <span style="font-size:1.35rem; font-weight:700; color:#fbbf24;">W = m × g</span><br><br>
                <b>W</b> = Gaya berat benda (satuan: <b>Newton / N</b>)<br>
                <b>m</b> = Massa benda (satuan: <b>kilogram / kg</b>)<br>
                <b>g</b> = Percepatan gravitasi tempat benda berada (satuan: <b>m/s²</b>)
            </div>
            <p style="color:#e2e8f0; line-height:1.65; margin-bottom:0;">
                <b>Contoh Kehidupan Sehari-hari:</b><br>
                Jika kamu menggendong tas sekolah bermassa <b>4 kg</b> di Bumi (<b>g = 9,81 m/s²</b>), maka gaya berat tas yang ditarik Bumi adalah
                <b>W = 4 kg × 9,81 m/s² = 39,24 N</b>. Di Bulan yang gravitasinya lebih kecil, gaya tarik pada tas yang sama akan jauh lebih kecil.
            </p>
        </div>
        """, unsafe_allow_html=True)

    elif bagian_aktif == "perbedaan":
        st.markdown("""
        <div class="calc-panel" style="border-color:#c084fc;">
            <h3 style="color:#c084fc; margin-top:0;">4. Perbedaan Massa dan Berat</h3>
            <p style="color:#f8fafc; line-height:1.65;">
                Dalam kehidupan sehari-hari, istilah <i>"berat"</i> sering tertukar dengan <i>"massa"</i>. Padahal dalam fisika keduanya berbeda:
            </p>
        </div>
        """, unsafe_allow_html=True)

        df_beda = pd.DataFrame({
            "Aspek Pembeda": [
                "Pengertian",
                "Jenis Besaran",
                "Satuan SI",
                "Nilai di Berbagai Tempat",
                "Rumus / Hubungan"
            ],
            "Massa (m)": [
                "Banyaknya materi yang menyusun benda",
                "Besaran pokok (skalar, tanpa arah)",
                "Kilogram (kg)",
                "Selalu tetap di mana pun",
                "Dasar penyusun materi (diukur dengan neraca)"
            ],
            "Berat (W)": [
                "Gaya tarik gravitasi pada benda",
                "Besaran turunan gaya (vektor, mengarah ke pusat gravitasi)",
                "Newton (N)",
                "Berubah sesuai percepatan gravitasi (g)",
                "W = m × g (bergantung pada m dan g)"
            ]
        })
        st.dataframe(df_beda, use_container_width=True, hide_index=True)

        st.write("")
        st.markdown("""
        <div class="formula-banner" style="border-color:#c084fc;">
            <b>Contoh Kehidupan Sehari-hari:</b><br>
            Saat astronaut berada di Bulan, tubuhnya terasa ringan sehingga ia bisa melompat tinggi karena <b>beratnya mengecil</b>,
            bukan karena <b>massanya hilang</b>.
        </div>
        """, unsafe_allow_html=True)

    elif bagian_aktif == "planet":
        st.markdown("""
        <div class="calc-panel" style="border-color:#38bdf8;">
            <h3 style="color:#38bdf8; margin-top:0;">5. Nilai Gravitasi di Berbagai Planet</h3>
            <p style="color:#f8fafc; line-height:1.65;">
                Setiap planet dan benda langit memiliki nilai percepatan gravitasi (<b>g</b>) yang berbeda.
                Berikut perbandingan nilai gravitasi pada 6 pos misi di aplikasi <b>Gravity Adventure</b> untuk benda acuan bermassa <b>10 kg</b>:
            </p>
        </div>
        """, unsafe_allow_html=True)

        tabel_planet = []
        for nama_p in URUTAN_MISI:
            d_p = PLANET_DATA[nama_p]
            tabel_planet.append({
                "Pos": d_p["pos"],
                "Planet / Satelit": nama_p,
                "Gravitasi g (m/s²)": d_p["g"],
                "Berat Benda 10 kg (N)": 10.0 * d_p["g"],
                "Keterangan Singkat": d_p["fakta"]
            })
        st.dataframe(
            pd.DataFrame(tabel_planet).style.format({
                "Gravitasi g (m/s²)": "{:.2f}",
                "Berat Benda 10 kg (N)": "{:.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        st.write("")
        st.markdown("""
        <div class="formula-banner">
            <b>Contoh Kehidupan Sehari-hari &amp; Misi Antariksa:</b><br>
            Wahana pendarat di <b>Mars (g = 3,72 m/s²)</b> mengalami tarikan gravitasi jauh lebih kecil daripada di <b>Jupiter (g = 24,79 m/s²)</b>,
            sehingga gaya berat wahana di Jupiter melonjak sekitar 2,5 kali lipat dibanding di Bumi.
        </div>
        """, unsafe_allow_html=True)

    elif bagian_aktif == "contoh":
        st.markdown("""
        <div class="calc-panel" style="border-color:#4ade80;">
            <h3 style="color:#4ade80; margin-top:0;">6. Contoh Soal dan Penyelesaiannya</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="calc-panel">
            <h4 style="color:#fbbf24; margin-top:0;">Contoh Soal 1: Menghitung Berat di Bumi</h4>
            <p style="color:#f8fafc;">
                Sebuah koper perjalanan memiliki massa <b>m = 15 kg</b> di Bumi. Jika percepatan gravitasi Bumi <b>g = 9,81 m/s²</b>,
                berapakah gaya berat koper tersebut?
            </p>
            <p style="color:#cbd5e1; margin-bottom:4px;"><b>Diketahui:</b> m = 15 kg, g = 9,81 m/s²</p>
            <p style="color:#cbd5e1; margin-bottom:4px;"><b>Ditanya:</b> W = ... ?</p>
            <p style="color:#4ade80; font-weight:700; margin-bottom:0;">
                Penyelesaian: W = m × g = 15 kg × 9,81 m/s² = 147,15 N.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="calc-panel">
            <h4 style="color:#fbbf24; margin-top:0;">Contoh Soal 2: Perbandingan Massa dan Berat di Bulan</h4>
            <p style="color:#f8fafc;">
                Seorang siswa bermassa <b>40 kg</b> melakukan simulasi ke Bulan dengan percepatan gravitasi <b>g = 1,62 m/s²</b>.
                Berapakah massa dan gaya berat siswa tersebut di Bulan?
            </p>
            <p style="color:#cbd5e1; margin-bottom:4px;"><b>Diketahui:</b> m = 40 kg, g<sub>Bulan</sub> = 1,62 m/s²</p>
            <p style="color:#cbd5e1; margin-bottom:4px;"><b>Ditanya:</b> Massa di Bulan dan Berat (W) di Bulan</p>
            <p style="color:#4ade80; font-weight:700; margin-bottom:0;">
                Penyelesaian:<br>
                • Massa tetap = <b>40 kg</b> (karena banyaknya materi tidak berubah).<br>
                • Berat di Bulan: W = m × g<sub>Bulan</sub> = 40 kg × 1,62 m/s² = <b>64,80 N</b>.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    b1, b2 = st.columns(2, gap="medium")
    with b1:
        if st.button("🚀 Coba Simulasi di Ruang Misi", use_container_width=True):
            st.session_state.halaman = "misi_explorer"
            st.rerun()
    with b2:
        if st.button("📝 Uji Pemahaman di Kuis Latihan Akhir", use_container_width=True):
            st.session_state.halaman = "kuis_akhir"
            st.rerun()
