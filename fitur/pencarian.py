"""Fitur 4: Pencarian & Filter Status Keaktifan."""

from __future__ import annotations

import streamlit as st

from fitur.komponen import konfigurasi_kolom_rekap, siapkan_df_rekap
from logika import KATEGORI_KEAKTIFAN, filter_rekap_anggota


def tampilkan_pencarian_filter(
    data_rekap: list[dict[str, str | int | float]],
) -> None:
    """Merender tampilan Fitur 4: pencarian nama/NIM dan filter kategori."""
    if not data_rekap:
        st.caption("Belum ada data anggota untuk dicari atau difilter.")
        return

    with st.container(horizontal=True, vertical_alignment="bottom"):
        kata_kunci = st.text_input(
            "Cari nama atau NIM",
            type="search",
            live="250ms",
            placeholder="Ketik nama atau NIM anggota...",
        )
        pilihan_kategori = st.segmented_control(
            "Kategori keaktifan",
            options=["Semua", *KATEGORI_KEAKTIFAN],
            default="Semua",
            selection_mode="single",
        )

    kategori_aktif = pilihan_kategori or "Semua"
    hasil_filter = filter_rekap_anggota(data_rekap, kata_kunci, kategori_aktif)

    ringkasan_filter = {k: 0 for k in KATEGORI_KEAKTIFAN}
    for baris in hasil_filter:
        ringkasan_filter[str(baris["Kategori"])] += 1

    with st.grid(4):
        st.metric(
            "Hasil ditemukan",
            len(hasil_filter),
            border=True,
            height="stretch",
        )
        st.metric(
            "Sangat Aktif",
            ringkasan_filter["Sangat Aktif"],
            border=True,
            height="stretch",
        )
        st.metric(
            "Aktif",
            ringkasan_filter["Aktif"],
            border=True,
            height="stretch",
        )
        st.metric(
            "Kurang Aktif",
            ringkasan_filter["Kurang Aktif"],
            border=True,
            height="stretch",
        )

    with st.container(border=True):
        if hasil_filter:
            st.dataframe(
                siapkan_df_rekap(hasil_filter),
                column_config=konfigurasi_kolom_rekap(),
                hide_index=True,
                alt="Daftar anggota yang cocok dengan pencarian dan filter kategori keaktifan",
            )
        else:
            st.caption(
                "Tidak ada anggota yang sesuai dengan kriteria pencarian atau filter."
            )
