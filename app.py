"""
Antarmuka Web Streamlit: Pencatat Kehadiran Rapat & Rekap Keaktifan Anggota.
Proyek Akhir Dasar-Dasar Pemrograman (DDP) - Kelompok 18, STT Terpadu Nurul Fikri.
"""

from datetime import date, datetime

import pandas as pd
import streamlit as st

from logika import (
    KATEGORI_KEAKTIFAN,
    STATUS_KEHADIRAN,
    Anggota,
    SesiRapat,
    buat_data_contoh,
    catat_kehadiran_sesi,
    filter_rekap_anggota,
    hitung_ringkasan_rapat,
    rekap_semua_anggota,
    validasi_anggota,
    validasi_sesi_rapat,
)

st.set_page_config(
    page_title="Pencatat kehadiran rapat",
    page_icon=":material/fact_check:",
    layout="wide",
)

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
    """Membuat ID unik untuk sesi rapat baru."""
    id_sesi = f"RPT-{st.session_state.counter_sesi:03d}"
    st.session_state.counter_sesi += 1
    return id_sesi


def siapkan_df_rekap(baris_rekap: list[dict[str, str | int | float]]) -> pd.DataFrame:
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


@st.dialog("Tambah anggota")
def dialog_tambah_anggota() -> None:
    """Dialog input anggota baru."""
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
def dialog_tambah_sesi() -> None:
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
# HEADER UTAMA
# ==============================================================================
st.title("Pencatat kehadiran rapat")
st.caption("Rekap absensi rapat dan evaluasi keaktifan anggota organisasi mahasiswa.")

daftar_anggota: list[Anggota] = st.session_state.daftar_anggota
daftar_sesi: list[SesiRapat] = st.session_state.daftar_sesi

tab_data, tab_absen, tab_rekap, tab_cari = st.tabs(
    [
        ":material/group: Anggota & sesi",
        ":material/fact_check: Pencatatan kehadiran",
        ":material/bar_chart: Rekap keaktifan",
        ":material/search: Pencarian & filter",
    ]
)


# ==============================================================================
# FITUR 1: Manajemen Data Anggota & Sesi Rapat
# ==============================================================================
with tab_data:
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
                    dialog_tambah_anggota()

            if daftar_anggota:
                df_anggota = pd.DataFrame(
                    [
                        {**a.to_dict(), "Aksi": ":material/delete: Hapus"}
                        for a in daftar_anggota
                    ]
                )

                def hapus_baris_anggota() -> None:
                    klik = st.session_state.aksi_hapus_anggota
                    if klik is None:
                        return
                    idx = int(klik["row"])
                    if 0 <= idx < len(st.session_state.daftar_anggota):
                        terhapus = st.session_state.daftar_anggota.pop(idx)
                        for sesi in st.session_state.daftar_sesi:
                            sesi.kehadiran.pop(terhapus.nim, None)
                        st.toast(
                            f"Anggota {terhapus.nama} dihapus.",
                            icon=":material/delete:",
                        )

                st.dataframe(
                    df_anggota,
                    column_config={
                        "Aksi": st.column_config.ButtonColumn(
                            "Aksi",
                            type="tertiary",
                            width="small",
                            on_click=hapus_baris_anggota,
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
                    dialog_tambah_sesi()

            if daftar_sesi:
                df_sesi = pd.DataFrame(
                    [
                        {**s.to_dict(), "Aksi": ":material/delete: Hapus"}
                        for s in daftar_sesi
                    ]
                )

                def hapus_baris_sesi() -> None:
                    klik = st.session_state.aksi_hapus_sesi
                    if klik is None:
                        return
                    idx = int(klik["row"])
                    if 0 <= idx < len(st.session_state.daftar_sesi):
                        terhapus = st.session_state.daftar_sesi.pop(idx)
                        st.toast(
                            f"Sesi '{terhapus.judul}' dihapus.",
                            icon=":material/delete:",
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
                            on_click=hapus_baris_sesi,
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


# ==============================================================================
# FITUR 2: Pencatatan Kehadiran Rapat
# ==============================================================================
with tab_absen:
    if not daftar_anggota or not daftar_sesi:
        st.warning(
            "Tambahkan minimal 1 anggota dan 1 sesi rapat di tab Anggota & sesi terlebih dahulu.",
            icon=":material/info:",
        )
    else:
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
                        default=status_lama
                        if status_lama in STATUS_KEHADIRAN
                        else "Hadir",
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
        else:
            with st.container(border=True):
                st.caption(
                    f"Ubah kolom Status pada tabel di bawah, lalu klik Simpan untuk sesi {sesi_terpilih.judul}."
                )
                df_massal_awal = pd.DataFrame(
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
                df_massal_edit = st.data_editor(
                    df_massal_awal,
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
                    for _, baris in df_massal_edit.iterrows():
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


# ==============================================================================
# FITUR 3: Rekap Persentase & Kategori Keaktifan
# ==============================================================================
data_rekap = rekap_semua_anggota(daftar_anggota, daftar_sesi, float(ambang_aktif))
ringkasan = hitung_ringkasan_rapat(
    daftar_anggota, daftar_sesi, data_rekap, float(ambang_aktif)
)

with tab_rekap:
    if not daftar_anggota:
        st.caption("Belum ada data anggota untuk direkap.")
    else:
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


# ==============================================================================
# FITUR 4: Pencarian & Filter Status Keaktifan
# ==============================================================================
with tab_cari:
    if not daftar_anggota:
        st.caption("Belum ada data anggota untuk dicari atau difilter.")
    else:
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
