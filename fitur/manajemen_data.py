"""Fitur 1: Manajemen Data Anggota & Sesi Rapat."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from fitur.komponen import buat_id_sesi_baru
from logika import Anggota, SesiRapat, validasi_anggota, validasi_sesi_rapat


@st.dialog("Tambah anggota")
def _dialog_tambah_anggota() -> None:
    """Dialog input data anggota baru."""
    with st.form("form_tambah_anggota", border=False):
        nim_input = st.text_input("NIM / ID anggota", placeholder="0110226060")
        nama_input = st.text_input("Nama lengkap", placeholder="Lulu Qolbi Nadifah")
        divisi_input = st.text_input("Divisi", placeholder="Sekretaris")
        submitted = st.form_submit_button(
            "Simpan anggota", type="primary", width="stretch"
        )

        if submitted:
            valid, pesan = validasi_anggota(
                nim_input,
                nama_input,
                divisi_input,
                st.session_state.daftar_anggota,
            )
            if valid:
                st.session_state.daftar_anggota.append(
                    Anggota(nim_input, nama_input, divisi_input)
                )
                st.toast(
                    f"Anggota {nama_input.strip()} ditambahkan.",
                    icon=":material/check_circle:",
                )
                st.rerun()
            else:
                st.error(pesan)


@st.dialog("Tambah sesi rapat")
def _dialog_tambah_sesi() -> None:
    """Dialog input sesi rapat baru."""
    with st.form("form_tambah_sesi", border=False):
        judul_input = st.text_input(
            "Judul rapat", placeholder="Rapat koordinasi program kerja"
        )
        tanggal_input = st.date_input("Tanggal rapat", value=date.today())
        submitted = st.form_submit_button(
            "Simpan sesi", type="primary", width="stretch"
        )

        if submitted:
            tanggal_str = tanggal_input.strftime("%Y-%m-%d")
            valid, pesan = validasi_sesi_rapat(
                judul_input, tanggal_str, st.session_state.daftar_sesi
            )
            if valid:
                st.session_state.daftar_sesi.append(
                    SesiRapat(buat_id_sesi_baru(), judul_input, tanggal_str)
                )
                st.toast(
                    f"Sesi '{judul_input.strip()}' ditambahkan.",
                    icon=":material/check_circle:",
                )
                st.rerun()
            else:
                st.error(pesan)


def _hapus_baris_anggota() -> None:
    klik = st.session_state.aksi_hapus_anggota
    if klik is None:
        return
    idx = int(klik["row"])
    if 0 <= idx < len(st.session_state.daftar_anggota):
        terhapus = st.session_state.daftar_anggota.pop(idx)
        for sesi in st.session_state.daftar_sesi:
            sesi.kehadiran.pop(terhapus.nim, None)
        st.toast(f"Anggota {terhapus.nama} dihapus.", icon=":material/delete:")


def _hapus_baris_sesi() -> None:
    klik = st.session_state.aksi_hapus_sesi
    if klik is None:
        return
    idx = int(klik["row"])
    if 0 <= idx < len(st.session_state.daftar_sesi):
        terhapus = st.session_state.daftar_sesi.pop(idx)
        st.toast(f"Sesi '{terhapus.judul}' dihapus.", icon=":material/delete:")


def tampilkan_manajemen_data(
    daftar_anggota: list[Anggota],
    daftar_sesi: list[SesiRapat],
) -> None:
    """Merender tampilan Fitur 1: daftar anggota dan sesi rapat."""
    kol_anggota, kol_sesi = st.columns(2, gap="large")

    with kol_anggota:
        with st.container(border=True):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                st.subheader(f"Anggota ({len(daftar_anggota)})")
                if st.button(
                    "Tambah anggota",
                    icon=":material/person_add:",
                    type="primary",
                    key="btn_buka_tambah_anggota",
                ):
                    _dialog_tambah_anggota()

            if daftar_anggota:
                df_anggota = pd.DataFrame(
                    [
                        {**a.to_dict(), "Aksi": ":material/delete: Hapus"}
                        for a in daftar_anggota
                    ]
                )
                st.dataframe(
                    df_anggota,
                    column_config={
                        "Aksi": st.column_config.ButtonColumn(
                            "Aksi",
                            type="tertiary",
                            width="small",
                            on_click=_hapus_baris_anggota,
                            key="aksi_hapus_anggota",
                        ),
                    },
                    hide_index=True,
                    alt="Daftar anggota organisasi yang terdaftar",
                )
            else:
                st.caption(
                    "Belum ada anggota terdaftar. Klik 'Tambah anggota' atau muat data contoh di sidebar."
                )

    with kol_sesi:
        with st.container(border=True):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                st.subheader(f"Sesi rapat ({len(daftar_sesi)})")
                if st.button(
                    "Tambah sesi",
                    icon=":material/event_available:",
                    type="primary",
                    key="btn_buka_tambah_sesi",
                ):
                    _dialog_tambah_sesi()

            if daftar_sesi:
                df_sesi = pd.DataFrame(
                    [
                        {**s.to_dict(), "Aksi": ":material/delete: Hapus"}
                        for s in daftar_sesi
                    ]
                )
                st.dataframe(
                    df_sesi,
                    column_config={
                        "ID Sesi": st.column_config.TextColumn("ID", width="small"),
                        "Jumlah Tercatat": st.column_config.NumberColumn(
                            "Tercatat", format="%d", width="small"
                        ),
                        "Aksi": st.column_config.ButtonColumn(
                            "Aksi",
                            type="tertiary",
                            width="small",
                            on_click=_hapus_baris_sesi,
                            key="aksi_hapus_sesi",
                        ),
                    },
                    hide_index=True,
                    alt="Daftar sesi rapat organisasi yang aktif",
                )
            else:
                st.caption(
                    "Belum ada sesi rapat. Klik 'Tambah sesi' untuk membuat jadwal rapat pertama."
                )
