"""Helper UI bersama dan manajemen st.session_state."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from logika import KATEGORI_KEAKTIFAN, STATUS_KEHADIRAN

WARNA_STATUS = ["#059669", "#1D4ED8", "#EA580C", "#DC2626", "#64748B"]
OPSI_STATUS_BADGE = [*STATUS_KEHADIRAN, "Belum dicatat"]
WARNA_KATEGORI = ["#059669", "#1D4ED8", "#DC2626"]


def inisialisasi_state() -> None:
    """Menginisialisasi struktur koleksi pada st.session_state."""
    if "daftar_anggota" not in st.session_state:
        st.session_state.daftar_anggota = []
    if "daftar_sesi" not in st.session_state:
        st.session_state.daftar_sesi = []
    if "log_kehadiran" not in st.session_state:
        st.session_state.log_kehadiran = []
    if "counter_sesi" not in st.session_state:
        st.session_state.counter_sesi = 1


def buat_id_sesi_baru() -> str:
    """Membuat ID unik berurutan untuk sesi rapat baru."""
    id_sesi = f"RPT-{st.session_state.counter_sesi:03d}"
    st.session_state.counter_sesi += 1
    return id_sesi


def siapkan_df_rekap(
    baris_rekap: list[dict[str, str | int | float]],
) -> pd.DataFrame:
    """Mengubah list rekap menjadi DataFrame dengan kolom Kategori berbentuk list untuk badge."""
    df = pd.DataFrame(baris_rekap)
    df["Kategori"] = df["Kategori"].apply(lambda nilai: [str(nilai)])
    return df


def konfigurasi_kolom_rekap() -> dict[str, object]:
    """Konfigurasi tampilan kolom tabel rekap keaktifan."""
    return {
        "NIM": st.column_config.TextColumn("NIM", pinned=True),
        "Nama": st.column_config.TextColumn("Nama", pinned=True),
        "Divisi": st.column_config.TextColumn("Divisi"),
        "Hadir": st.column_config.NumberColumn("Hadir", format="%d"),
        "Izin": st.column_config.NumberColumn("Izin", format="%d"),
        "Sakit": st.column_config.NumberColumn("Sakit", format="%d"),
        "Alpa": st.column_config.NumberColumn("Alpa", format="%d"),
        "Total Sesi": st.column_config.NumberColumn("Sesi", format="%d"),
        "Persentase (%)": st.column_config.ProgressColumn(
            "Kehadiran",
            min_value=0,
            max_value=100,
            format="%.1f%%",
        ),
        "Kategori": st.column_config.MultiselectColumn(
            "Kategori",
            options=list(KATEGORI_KEAKTIFAN),
            color=WARNA_KATEGORI,
        ),
    }
