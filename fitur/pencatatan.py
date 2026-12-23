"""Fitur 2: Pencatatan Kehadiran Rapat."""

from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from fitur.komponen import OPSI_STATUS_BADGE, WARNA_STATUS
from logika import STATUS_KEHADIRAN, Anggota, SesiRapat, catat_kehadiran_sesi


def _form_per_anggota(
    sesi_terpilih: SesiRapat,
    daftar_anggota: list[Anggota],
) -> None:
    """Form pencatatan kehadiran satu per satu anggota."""
    with st.container(border=True):
        opsi_anggota = {
            f"{a.nim} · {a.nama} ({a.divisi})": a for a in daftar_anggota
        }
        with st.form("form_catat_kehadiran", border=False):
            label_anggota = st.selectbox(
                "Anggota", options=list(opsi_anggota.keys())
            )
            anggota_terpilih = opsi_anggota[label_anggota]
            status_lama = sesi_terpilih.kehadiran.get(
                anggota_terpilih.nim, "Hadir"
            )
            status_pilihan = st.segmented_control(
                "Status kehadiran",
                options=list(STATUS_KEHADIRAN),
                default=status_lama if status_lama in STATUS_KEHADIRAN else "Hadir",
                selection_mode="single",
            )
            simpan = st.form_submit_button(
                "Simpan kehadiran",
                icon=":material/save:",
                type="primary",
            )

            if simpan:
                status_dipilih = status_pilihan or ""
                berhasil, pesan = catat_kehadiran_sesi(
                    sesi_terpilih,
                    anggota_terpilih.nim,
                    status_dipilih,
                    daftar_anggota,
                )
                if berhasil:
                    st.session_state.log_kehadiran.insert(
                        0,
                        {
                            "Waktu": datetime.now().strftime("%H:%M:%S"),
                            "Sesi": sesi_terpilih.judul,
                            "NIM": anggota_terpilih.nim,
                            "Nama": anggota_terpilih.nama,
                            "Status": status_dipilih,
                        },
                    )
                    st.success(pesan, icon=":material/check_circle:")
                else:
                    st.error(pesan, icon=":material/error:")


def _form_massal(
    sesi_terpilih: SesiRapat,
    daftar_anggota: list[Anggota],
) -> None:
    """Tabel editor pencatatan kehadiran massal untuk seluruh anggota."""
    with st.container(border=True):
        st.caption(
            f"Ubah kolom Status pada tabel di bawah, lalu klik Simpan untuk sesi {sesi_terpilih.judul}."
        )
        df_awal = pd.DataFrame(
            [
                {
                    "NIM": a.nim,
                    "Nama": a.nama,
                    "Divisi": a.divisi,
                    "Status": sesi_terpilih.kehadiran.get(a.nim, "Hadir"),
                }
                for a in daftar_anggota
            ]
        )
        df_edit = st.data_editor(
            df_awal,
            disabled=["NIM", "Nama", "Divisi"],
            column_config={
                "Status": st.column_config.SelectboxColumn(
                    "Status",
                    options=list(STATUS_KEHADIRAN),
                    required=True,
                )
            },
            hide_index=True,
            key=f"editor_massal_{sesi_terpilih.id_sesi}",
            alt="Tabel input kehadiran massal seluruh anggota pada sesi terpilih",
        )
        if st.button(
            "Simpan semua kehadiran",
            icon=":material/save:",
            type="primary",
            key="btn_simpan_massal",
        ):
            jumlah = 0
            waktu_skrg = datetime.now().strftime("%H:%M:%S")
            for _, baris in df_edit.iterrows():
                nim_baris = str(baris["NIM"])
                nama_baris = str(baris["Nama"])
                status_baris = str(baris["Status"])
                berhasil, _ = catat_kehadiran_sesi(
                    sesi_terpilih, nim_baris, status_baris, daftar_anggota
                )
                if berhasil:
                    jumlah += 1
                    st.session_state.log_kehadiran.insert(
                        0,
                        {
                            "Waktu": waktu_skrg,
                            "Sesi": sesi_terpilih.judul,
                            "NIM": nim_baris,
                            "Nama": nama_baris,
                            "Status": status_baris,
                        },
                    )
            st.success(
                f"{jumlah} catatan kehadiran pada '{sesi_terpilih.judul}' berhasil disimpan.",
                icon=":material/check_circle:",
            )


def tampilkan_pencatatan_kehadiran(
    daftar_anggota: list[Anggota],
    daftar_sesi: list[SesiRapat],
) -> None:
    """Merender tampilan Fitur 2: pencatatan kehadiran dan log sesi."""
    if not daftar_anggota or not daftar_sesi:
        st.warning(
            "Tambahkan minimal 1 anggota dan 1 sesi rapat di tab Anggota & sesi terlebih dahulu.",
            icon=":material/info:",
        )
        return

    opsi_sesi = {
        f"{s.id_sesi} · {s.judul} ({s.tanggal})": s for s in daftar_sesi
    }

    with st.container(horizontal=True, vertical_alignment="bottom"):
        label_sesi = st.selectbox(
            "Sesi rapat", options=list(opsi_sesi.keys()), key="pilih_sesi_absen"
        )
        mode_input = st.segmented_control(
            "Mode pencatatan",
            options=["Per anggota", "Massal"],
            default="Per anggota",
            selection_mode="single",
            key="mode_catat_absen",
        )

    sesi_terpilih = opsi_sesi[label_sesi]
    mode_aktif = mode_input or "Per anggota"

    if mode_aktif == "Per anggota":
        _form_per_anggota(sesi_terpilih, daftar_anggota)
    else:
        _form_massal(sesi_terpilih, daftar_anggota)

    kol_status, kol_log = st.columns([3, 2], gap="large")
    with kol_status:
        with st.container(border=True):
            st.subheader(f"Kehadiran · {sesi_terpilih.judul}")
            df_sesi_status = pd.DataFrame(
                [
                    {
                        "NIM": a.nim,
                        "Nama": a.nama,
                        "Divisi": a.divisi,
                        "Status": [
                            sesi_terpilih.kehadiran.get(a.nim, "Belum dicatat")
                        ],
                    }
                    for a in daftar_anggota
                ]
            )
            st.dataframe(
                df_sesi_status,
                column_config={
                    "Status": st.column_config.MultiselectColumn(
                        "Status",
                        options=OPSI_STATUS_BADGE,
                        color=WARNA_STATUS,
                    )
                },
                hide_index=True,
                alt="Daftar status kehadiran anggota pada sesi rapat terpilih",
            )

    with kol_log:
        with st.container(border=True):
            st.subheader("Log pencatatan")
            if st.session_state.log_kehadiran:
                df_log = pd.DataFrame(st.session_state.log_kehadiran[:20])
                df_log["Status"] = df_log["Status"].apply(lambda s: [str(s)])
                st.dataframe(
                    df_log,
                    column_config={
                        "Status": st.column_config.MultiselectColumn(
                            "Status",
                            options=list(STATUS_KEHADIRAN),
                            color=WARNA_STATUS[:4],
                        )
                    },
                    hide_index=True,
                    alt="Riwayat terbaru pencatatan kehadiran rapat",
                )
            else:
                st.caption("Belum ada pencatatan pada sesi aplikasi ini.")
