"""
Entry point Streamlit: Pencatat Kehadiran Rapat & Rekap Keaktifan Anggota.
Proyek Akhir Dasar-Dasar Pemrograman (DDP) - Kelompok 18, STT Terpadu Nurul Fikri.
"""

import streamlit as st

from fitur.komponen import inisialisasi_state
from fitur.manajemen_data import tampilkan_manajemen_data
from fitur.pencarian import tampilkan_pencarian_filter
from fitur.pencatatan import tampilkan_pencatatan_kehadiran
from fitur.rekap import tampilkan_rekap_keaktifan
from logika import (
    Anggota,
    SesiRapat,
    buat_data_contoh,
    hitung_ringkasan_rapat,
    rekap_semua_anggota,
)

st.set_page_config(
    page_title="Pencatat kehadiran rapat",
    page_icon=":material/fact_check:",
    layout="wide",
)

inisialisasi_state()

# ==============================================================================
# SIDEBAR: Pengaturan global
# ==============================================================================
with st.sidebar:
    st.subheader("Pengaturan keaktifan", icon=":material/tune:")
    ambang_aktif = st.slider(
        "Ambang minimal aktif (%)",
        min_value=50,
        max_value=95,
        value=75,
        step=5,
    )
    batas_sangat_aktif = min(100, ambang_aktif + 15)
    st.caption(
        f"Sangat Aktif: ≥ {batas_sangat_aktif}%  \n"
        f"Aktif: {ambang_aktif}% – {batas_sangat_aktif - 1}%  \n"
        f"Kurang Aktif: < {ambang_aktif}%"
    )

    st.space("small")
    st.subheader("Data", icon=":material/database:")
    if st.button(
        "Muat data contoh",
        icon=":material/download:",
        width="stretch",
    ):
        anggota_contoh, sesi_contoh = buat_data_contoh()
        st.session_state.daftar_anggota = anggota_contoh
        st.session_state.daftar_sesi = sesi_contoh
        st.session_state.counter_sesi = len(sesi_contoh) + 1
        st.session_state.log_kehadiran = []
        st.toast("Data contoh berhasil dimuat.", icon=":material/check_circle:")
        st.rerun()

    if st.button(
        "Reset semua data",
        icon=":material/restart_alt:",
        width="stretch",
    ):
        st.session_state.daftar_anggota = []
        st.session_state.daftar_sesi = []
        st.session_state.log_kehadiran = []
        st.session_state.counter_sesi = 1
        st.toast("Semua data telah dikosongkan.", icon=":material/info:")
        st.rerun()

    st.space("medium")
    st.caption("Kelompok 18 · DDP TI01 Siang  \nSTT Terpadu Nurul Fikri")

# ==============================================================================
# HEADER & NAVIGASI TAB PER FITUR
# ==============================================================================
st.title("Pencatat kehadiran rapat")
st.caption("Rekap absensi rapat dan evaluasi keaktifan anggota organisasi mahasiswa.")

daftar_anggota: list[Anggota] = st.session_state.daftar_anggota
daftar_sesi: list[SesiRapat] = st.session_state.daftar_sesi
data_rekap = rekap_semua_anggota(daftar_anggota, daftar_sesi, float(ambang_aktif))
ringkasan = hitung_ringkasan_rapat(
    daftar_anggota, daftar_sesi, data_rekap, float(ambang_aktif)
)

tab_data, tab_absen, tab_rekap, tab_cari = st.tabs(
    [
        ":material/group: Anggota & sesi",
        ":material/fact_check: Pencatatan kehadiran",
        ":material/bar_chart: Rekap keaktifan",
        ":material/search: Pencarian & filter",
    ]
)

with tab_data:
    tampilkan_manajemen_data(daftar_anggota, daftar_sesi)

with tab_absen:
    tampilkan_pencatatan_kehadiran(daftar_anggota, daftar_sesi)

with tab_rekap:
    tampilkan_rekap_keaktifan(data_rekap, ringkasan)

with tab_cari:
    tampilkan_pencarian_filter(data_rekap)
