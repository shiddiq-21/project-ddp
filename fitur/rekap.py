"""Fitur 3: Rekap Persentase & Kategori Keaktifan Anggota."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from fitur.komponen import konfigurasi_kolom_rekap, siapkan_df_rekap


def tampilkan_rekap_keaktifan(
    data_rekap: list[dict[str, str | int | float]],
    ringkasan: dict[str, object],
) -> None:
    """Merender tampilan Fitur 3: metrik ringkasan, tabel rekap, dan unduh CSV."""
    if not data_rekap:
        st.caption("Belum ada data anggota untuk direkap.")
        return

    jumlah_kat = ringkasan["jumlah_per_kategori"]
    with st.grid(4):
        st.metric(
            "Total anggota",
            ringkasan["total_anggota"],
            border=True,
            height="stretch",
        )
        st.metric(
            "Total sesi rapat",
            ringkasan["total_sesi"],
            border=True,
            height="stretch",
        )
        st.metric(
            "Rata-rata kehadiran",
            f"{ringkasan['rata_rata_kehadiran']}%",
            border=True,
            height="stretch",
        )
        st.metric(
            "Kurang aktif",
            jumlah_kat["Kurang Aktif"],
            border=True,
            height="stretch",
        )

    with st.container(border=True):
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.subheader("Rekap seluruh anggota")
                st.badge(
                    f"Sangat Aktif: {jumlah_kat['Sangat Aktif']}", color="green"
                )
                st.badge(f"Aktif: {jumlah_kat['Aktif']}", color="blue")
                st.badge(
                    f"Kurang Aktif: {jumlah_kat['Kurang Aktif']}", color="red"
                )

            csv_rekap = pd.DataFrame(data_rekap).to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Unduh CSV",
                data=csv_rekap,
                file_name="rekap_keaktifan_anggota.csv",
                mime="text/csv",
                icon=":material/download:",
            )

        st.dataframe(
            siapkan_df_rekap(data_rekap),
            column_config=konfigurasi_kolom_rekap(),
            hide_index=True,
            alt="Tabel rekap kehadiran, persentase, dan kategori keaktifan seluruh anggota",
        )
