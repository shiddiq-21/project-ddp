"""
Modul logika untuk aplikasi Pencatat Kehadiran Rapat & Rekap Keaktifan Anggota.
Proyek Akhir Dasar-Dasar Pemrograman (DDP) - Kelompok 18, STT Terpadu Nurul Fikri.
"""

from __future__ import annotations

STATUS_KEHADIRAN = ("Hadir", "Izin", "Sakit", "Alpa")
KATEGORI_KEAKTIFAN = ("Sangat Aktif", "Aktif", "Kurang Aktif")


class Anggota:
    """Representasi data anggota organisasi mahasiswa.

    Ditulis oleh: Lulu Qolbi Nadifah (Analis dan Perancang)
    """

    def __init__(self, nim: str, nama: str, divisi: str) -> None:
        self.nim = nim.strip()
        self.nama = nama.strip()
        self.divisi = divisi.strip()

    def to_dict(self) -> dict[str, str]:
        return {
            "NIM": self.nim,
            "Nama": self.nama,
            "Divisi": self.divisi,
        }


class SesiRapat:
    """Representasi satu sesi rapat beserta catatan kehadiran per NIM.

    Ditulis oleh: Abi Bakrin Lubis (Pengembang Logika)
    """

    def __init__(
        self,
        id_sesi: str,
        judul: str,
        tanggal: str,
        kehadiran: dict[str, str] | None = None,
    ) -> None:
        self.id_sesi = id_sesi.strip()
        self.judul = judul.strip()
        self.tanggal = tanggal.strip()
        # Dictionary berpasangan: {nim: status_kehadiran}
        self.kehadiran: dict[str, str] = dict(kehadiran) if kehadiran else {}

    def catat_kehadiran(self, nim: str, status: str) -> bool:
        """Menyimpan atau memperbarui status kehadiran anggota pada sesi ini.

        Mengembalikan True jika memperbarui data lama, False jika catatan baru.
        """
        nim_bersih = nim.strip()
        sudah_ada = nim_bersih in self.kehadiran
        self.kehadiran[nim_bersih] = status
        return sudah_ada

    def to_dict(self) -> dict[str, str | int]:
        return {
            "ID Sesi": self.id_sesi,
            "Judul Rapat": self.judul,
            "Tanggal": self.tanggal,
            "Jumlah Tercatat": len(self.kehadiran),
        }


def validasi_anggota(
    nim: str,
    nama: str,
    divisi: str,
    daftar_anggota: list[Anggota],
) -> tuple[bool, str]:
    """Memvalidasi input data anggota baru agar tidak kosong dan tidak duplikat."""
    nim_bersih = nim.strip()
    nama_bersih = nama.strip()
    divisi_bersih = divisi.strip()

    if not nim_bersih:
        return False, "NIM/ID anggota tidak boleh kosong."
    if not nama_bersih:
        return False, "Nama anggota tidak boleh kosong."
    if not divisi_bersih:
        return False, "Divisi anggota tidak boleh kosong."

    for anggota in daftar_anggota:
        if anggota.nim.lower() == nim_bersih.lower():
            return False, f"NIM/ID '{nim_bersih}' sudah terdaftar."

    return True, "Data anggota valid."


def validasi_sesi_rapat(
    judul: str,
    tanggal: str,
    daftar_sesi: list[SesiRapat],
) -> tuple[bool, str]:
    """Memvalidasi input sesi rapat baru agar tidak kosong dan tidak duplikat."""
    judul_bersih = judul.strip()
    tanggal_bersih = tanggal.strip()

    if not judul_bersih:
        return False, "Judul rapat tidak boleh kosong."
    if not tanggal_bersih:
        return False, "Tanggal rapat tidak boleh kosong."

    for sesi in daftar_sesi:
        if (
            sesi.judul.lower() == judul_bersih.lower()
            and sesi.tanggal == tanggal_bersih
        ):
            return (
                False,
                f"Sesi rapat '{judul_bersih}' pada tanggal {tanggal_bersih} sudah ada.",
            )

    return True, "Data sesi rapat valid."


def validasi_input_kehadiran(
    sesi_rapat: SesiRapat | None,
    nim: str,
    status: str,
    daftar_anggota: list[Anggota],
) -> tuple[bool, str]:
    """Memvalidasi input pencatatan kehadiran rapat.

    Ditulis oleh: Muhammad Reifan H. (Penguji dan Dokumentasi)
    """
    if sesi_rapat is None or not isinstance(sesi_rapat, SesiRapat):
        return False, "Sesi rapat belum dipilih atau tidak valid."

    nim_bersih = nim.strip() if isinstance(nim, str) else ""
    if not nim_bersih:
        return False, "Anggota belum dipilih."

    daftar_nim = {anggota.nim for anggota in daftar_anggota}
    if nim_bersih not in daftar_nim:
        return False, f"Anggota dengan NIM/ID '{nim_bersih}' tidak ditemukan."

    if status not in STATUS_KEHADIRAN:
        return (
            False,
            f"Status kehadiran '{status}' tidak valid. Pilihan: {', '.join(STATUS_KEHADIRAN)}.",
        )

    return True, "Input kehadiran valid."


def catat_kehadiran_sesi(
    sesi_rapat: SesiRapat | None,
    nim: str,
    status: str,
    daftar_anggota: list[Anggota],
) -> tuple[bool, str]:
    """Memvalidasi lalu menyimpan/memperbarui status kehadiran anggota pada sesi rapat."""
    valid, pesan = validasi_input_kehadiran(sesi_rapat, nim, status, daftar_anggota)
    if not valid or sesi_rapat is None:
        return False, pesan

    diperbarui = sesi_rapat.catat_kehadiran(nim, status)
    nama_anggota = next(
        (a.nama for a in daftar_anggota if a.nim == nim.strip()),
        nim.strip(),
    )
    aksi = "diperbarui" if diperbarui else "disimpan"
    return (
        True,
        f"Kehadiran {nama_anggota} ({nim.strip()}) pada '{sesi_rapat.judul}' berhasil {aksi} sebagai {status}.",
    )


def hitung_persentase_hadir(jumlah_hadir: int, total_sesi: int) -> float:
    """Menghitung persentase kehadiran anggota (0.0 - 100.0).

    Ditulis oleh: Lulu Qolbi Nadifah (Analis dan Perancang)
    """
    if total_sesi <= 0 or jumlah_hadir <= 0:
        return 0.0
    persentase = (jumlah_hadir / total_sesi) * 100
    return round(min(persentase, 100.0), 2)


def tentukan_kategori_keaktifan(
    persentase: float,
    ambang_aktif: float = 75.0,
    ambang_sangat_aktif: float | None = None,
) -> str:
    """Menentukan kategori keaktifan berdasarkan persentase kehadiran.

    Ditulis oleh: Abi Bakrin Lubis (Pengembang Logika)
    - Sangat Aktif : persentase >= ambang_sangat_aktif (default: min(100, ambang_aktif + 15))
    - Aktif        : persentase >= ambang_aktif
    - Kurang Aktif : persentase < ambang_aktif
    """
    batas_sangat_aktif = (
        ambang_sangat_aktif
        if ambang_sangat_aktif is not None
        else min(100.0, ambang_aktif + 15.0)
    )

    if persentase >= batas_sangat_aktif:
        return "Sangat Aktif"
    elif persentase >= ambang_aktif:
        return "Aktif"
    else:
        return "Kurang Aktif"


def rekap_semua_anggota(
    daftar_anggota: list[Anggota],
    daftar_sesi: list[SesiRapat],
    ambang_aktif: float = 75.0,
) -> list[dict[str, str | int | float]]:
    """Menyusun rekap kehadiran, persentase, dan kategori keaktifan seluruh anggota.

    Ditulis oleh: Muhammad Abdullah Ash Shiddiq (Pengembang Antarmuka dan Deploy)
    """
    hasil_rekap: list[dict[str, str | int | float]] = []
    total_sesi = len(daftar_sesi)

    for anggota in daftar_anggota:
        hitung_status = {"Hadir": 0, "Izin": 0, "Sakit": 0, "Alpa": 0}

        for sesi in daftar_sesi:
            status = sesi.kehadiran.get(anggota.nim)
            if status in hitung_status:
                hitung_status[status] += 1

        persentase = hitung_persentase_hadir(hitung_status["Hadir"], total_sesi)
        kategori = tentukan_kategori_keaktifan(persentase, ambang_aktif)

        hasil_rekap.append(
            {
                "NIM": anggota.nim,
                "Nama": anggota.nama,
                "Divisi": anggota.divisi,
                "Hadir": hitung_status["Hadir"],
                "Izin": hitung_status["Izin"],
                "Sakit": hitung_status["Sakit"],
                "Alpa": hitung_status["Alpa"],
                "Total Sesi": total_sesi,
                "Persentase (%)": persentase,
                "Kategori": kategori,
            }
        )

    return hasil_rekap


def filter_rekap_anggota(
    data_rekap: list[dict[str, str | int | float]],
    kata_kunci: str = "",
    kategori: str = "Semua",
) -> list[dict[str, str | int | float]]:
    """Menyaring daftar rekap anggota berdasarkan kata kunci (nama/NIM) dan kategori.

    Ditulis oleh: Muhammad Abdullah Ash Shiddiq (Pengembang Antarmuka dan Deploy)
    """
    kunci_bersih = kata_kunci.strip().lower()
    hasil_filter: list[dict[str, str | int | float]] = []

    for baris in data_rekap:
        cocok_kategori = kategori == "Semua" or baris["Kategori"] == kategori
        cocok_kunci = (
            not kunci_bersih
            or kunci_bersih in str(baris["Nama"]).lower()
            or kunci_bersih in str(baris["NIM"]).lower()
        )

        if cocok_kategori and cocok_kunci:
            hasil_filter.append(baris)

    return hasil_filter


def hitung_ringkasan_rapat(
    daftar_anggota: list[Anggota],
    daftar_sesi: list[SesiRapat],
    data_rekap: list[dict[str, str | int | float]] | None = None,
    ambang_aktif: float = 75.0,
) -> dict[str, object]:
    """Menghitung metrik ringkasan kehadiran dan distribusi kategori keaktifan.

    Ditulis oleh: Muhammad Reifan H. (Penguji dan Dokumentasi)
    """
    rekap = (
        data_rekap
        if data_rekap is not None
        else rekap_semua_anggota(daftar_anggota, daftar_sesi, ambang_aktif)
    )

    total_anggota = len(daftar_anggota)
    total_sesi = len(daftar_sesi)

    jumlah_per_kategori = {k: 0 for k in KATEGORI_KEAKTIFAN}
    total_status = {s: 0 for s in STATUS_KEHADIRAN}
    total_persentase = 0.0

    for baris in rekap:
        kategori = str(baris["Kategori"])
        if kategori in jumlah_per_kategori:
            jumlah_per_kategori[kategori] += 1

        for status in STATUS_KEHADIRAN:
            total_status[status] += int(baris[status])

        total_persentase += float(baris["Persentase (%)"])

    rata_rata_kehadiran = (
        round(total_persentase / total_anggota, 2) if total_anggota > 0 else 0.0
    )

    return {
        "total_anggota": total_anggota,
        "total_sesi": total_sesi,
        "rata_rata_kehadiran": rata_rata_kehadiran,
        "jumlah_per_kategori": jumlah_per_kategori,
        "total_status": total_status,
    }


def buat_data_contoh() -> tuple[list[Anggota], list[SesiRapat]]:
    """Menghasilkan data contoh organisasi untuk uji coba cepat."""
    anggota_contoh = [
        Anggota("0110226060", "Lulu Qolbi Nadifah", "Sekretaris"),
        Anggota("0110226105", "Muhammad Abdullah Ash Shiddiq", "Divisi IT"),
        Anggota("0110226165", "Muhammad Reifan H.", "Divisi Humas"),
        Anggota("0110226144", "Abi Bakrin Lubis", "Divisi Acara"),
        Anggota("0110226201", "Siti Rahmawati", "Bendahara"),
        Anggota("0110226202", "Budi Santoso", "Divisi Logistik"),
    ]

    sesi_contoh = [
        SesiRapat(
            "RPT-001",
            "Rapat Pembentukan Panitia",
            "2026-10-05",
            {
                "0110226060": "Hadir",
                "0110226105": "Hadir",
                "0110226165": "Hadir",
                "0110226144": "Hadir",
                "0110226201": "Izin",
                "0110226202": "Alpa",
            },
        ),
        SesiRapat(
            "RPT-002",
            "Rapat Koordinasi Program Kerja",
            "2026-10-19",
            {
                "0110226060": "Hadir",
                "0110226105": "Hadir",
                "0110226165": "Sakit",
                "0110226144": "Hadir",
                "0110226201": "Hadir",
                "0110226202": "Izin",
            },
        ),
        SesiRapat(
            "RPT-003",
            "Rapat Persiapan Teknis",
            "2026-11-02",
            {
                "0110226060": "Hadir",
                "0110226105": "Hadir",
                "0110226165": "Hadir",
                "0110226144": "Izin",
                "0110226201": "Hadir",
                "0110226202": "Alpa",
            },
        ),
        SesiRapat(
            "RPT-004",
            "Rapat Evaluasi Tengah Periode",
            "2026-11-16",
            {
                "0110226060": "Hadir",
                "0110226105": "Hadir",
                "0110226165": "Hadir",
                "0110226144": "Hadir",
                "0110226201": "Hadir",
                "0110226202": "Hadir",
            },
        ),
    ]

    return anggota_contoh, sesi_contoh
