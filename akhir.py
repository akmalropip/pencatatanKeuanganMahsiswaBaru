"""
Sistem Pencatatan Keuangan Mahasiswa Baru
Kelompok 14 - Program Studi Teknologi Informasi, Universitas Muhammadiyah Yogyakarta (2026)

Implementasi berbasis Pemrograman Berorientasi Objek (OOP) dalam Python:
- Encapsulation : Atribut private (__) dengan method getter dan kontrol akses
- Inheritance   : Pemasukan dan Pengeluaran mewarisi superclass Transaksi
- Polymorphism  : Method overriding (ubah, info) pada Pemasukan dan Pengeluaran
- Abstraction   : Transaksi sebagai Abstract Base Class (ABC) dengan @abstractmethod
"""

from abc import ABC, abstractmethod
from datetime import date, datetime, time, timedelta
import getpass
import json
import os
import sys
import uuid


# ==============================================================================
# 1. CLASS KATEGORI
# ==============================================================================
class Kategori:
    """Mengelompokkan pengeluaran dan anggaran."""

    def __init__(self, id_kategori: str, nama_kategori: str) -> None:
        self.__idKategori = id_kategori
        self.__namaKategori = nama_kategori

    def getId(self) -> str:
        return self.__idKategori

    def getNama(self) -> str:
        return self.__namaKategori

    def setNama(self, nama_baru: str) -> None:
        if nama_baru.strip():
            self.__namaKategori = nama_baru.strip()

    def to_dict(self) -> dict:
        return {
            "idKategori": self.__idKategori,
            "namaKategori": self.__namaKategori,
        }


# ==============================================================================
# 2. CLASS TRANSAKSI (ABSTRACT SUPERCLASS) & SUBCLASS PEMASUKAN / PENGELUARAN
# ==============================================================================
class Transaksi(ABC):
    """Abstract base class untuk seluruh transaksi keuangan."""

    def __init__(
        self,
        id_transaksi: str,
        nominal: float,
        tanggal: date,
        catatan: str = "",
    ) -> None:
        if nominal <= 0:
            raise ValueError("Nominal transaksi harus lebih dari 0.")
        self._idTransaksi = id_transaksi
        self._nominal = float(nominal)
        self._tanggal = tanggal
        self._catatan = catatan
        self._aktif = True

    def getId(self) -> str:
        return self._idTransaksi

    def getNominal(self) -> float:
        return self._nominal

    def getTanggal(self) -> date:
        return self._tanggal

    def getCatatan(self) -> str:
        return self._catatan

    def isAktif(self) -> bool:
        return self._aktif

    def hapus(self) -> None:
        """Menandai transaksi sebagai terhapus."""
        self._aktif = False

    @abstractmethod
    def ubah(
        self,
        nominal: float,
        tanggal: date,
        catatan: str,
        detail=None,
    ) -> None:
        """Memperbarui data transaksi (di-override oleh subclass)."""
        pass

    @abstractmethod
    def info(self) -> str:
        """Mengembalikan ringkasan teks transaksi."""
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        pass


class Pemasukan(Transaksi):
    """Subclass dari Transaksi untuk mencatat pemasukan dana."""

    def __init__(
        self,
        id_transaksi: str,
        nominal: float,
        tanggal: date,
        catatan: str,
        sumber: str,
    ) -> None:
        super().__init__(id_transaksi, nominal, tanggal, catatan)
        self.__sumber = sumber

    def getSumber(self) -> str:
        return self.__sumber

    def ubah(
        self,
        nominal: float,
        tanggal: date,
        catatan: str,
        detail: str | None = None,
    ) -> None:
        if nominal <= 0:
            raise ValueError("Nominal pemasukan harus lebih dari 0.")
        self._nominal = float(nominal)
        self._tanggal = tanggal
        self._catatan = catatan
        if detail is not None and detail.strip():
            self.__sumber = detail.strip()

    def info(self) -> str:
        return (
            f"[MASUK] {self._idTransaksi} | {self._tanggal.isoformat()} | "
            f"Rp{self._nominal:,.0f} | Sumber: {self.__sumber} | {self._catatan}"
        )

    def to_dict(self) -> dict:
        return {
            "tipe": "pemasukan",
            "idTransaksi": self._idTransaksi,
            "nominal": self._nominal,
            "tanggal": self._tanggal.isoformat(),
            "catatan": self._catatan,
            "sumber": self.__sumber,
        }


class Pengeluaran(Transaksi):
    """Subclass dari Transaksi untuk mencatat pengeluaran dana."""

    def __init__(
        self,
        id_transaksi: str,
        nominal: float,
        tanggal: date,
        catatan: str,
        kategori: Kategori,
    ) -> None:
        super().__init__(id_transaksi, nominal, tanggal, catatan)
        self.__kategori = kategori

    def getKategori(self) -> Kategori:
        return self.__kategori

    def ubah(
        self,
        nominal: float,
        tanggal: date,
        catatan: str,
        detail: Kategori | None = None,
    ) -> None:
        if nominal <= 0:
            raise ValueError("Nominal pengeluaran harus lebih dari 0.")
        self._nominal = float(nominal)
        self._tanggal = tanggal
        self._catatan = catatan
        if isinstance(detail, Kategori):
            self.__kategori = detail

    def info(self) -> str:
        return (
            f"[KELUAR] {self._idTransaksi} | {self._tanggal.isoformat()} | "
            f"Rp{self._nominal:,.0f} | Kategori: {self.__kategori.getNama()} | {self._catatan}"
        )

    def to_dict(self) -> dict:
        return {
            "tipe": "pengeluaran",
            "idTransaksi": self._idTransaksi,
            "nominal": self._nominal,
            "tanggal": self._tanggal.isoformat(),
            "catatan": self._catatan,
            "idKategori": self.__kategori.getId(),
        }


# ==============================================================================
# 3. CLASS PERINGATAN, ANGGARAN, DAN PENGINGAT
# ==============================================================================
class Peringatan:
    """Mengirim peringatan saat pengeluaran mendekati atau melewati anggaran."""

    def __init__(self, id_peringatan: str, pesan: str, waktu: datetime) -> None:
        self.__idPeringatan = id_peringatan
        self.__pesan = pesan
        self.__waktu = waktu

    def getPesan(self) -> str:
        return self.__pesan

    def kirimPeringatan(self) -> str:
        teks = f"[PERINGATAN {self.__waktu.strftime('%d-%m-%Y %H:%M')}] {self.__pesan}"
        print(teks)
        return teks


class Anggaran:
    """Menyimpan batas pengeluaran per periode dan menghitung pemakaian serta sisanya."""

    def __init__(
        self,
        id_anggaran: str,
        kategori: Kategori,
        batas_nominal: float,
        tanggal_mulai: date,
        tanggal_akhir: date,
    ) -> None:
        if batas_nominal <= 0:
            raise ValueError("Batas anggaran harus lebih dari 0.")
        if tanggal_akhir < tanggal_mulai:
            raise ValueError("Tanggal akhir tidak boleh sebelum tanggal mulai.")
        self.__idAnggaran = id_anggaran
        self.__kategori = kategori
        self.__batasNominal = float(batas_nominal)
        self.__tanggalMulai = tanggal_mulai
        self.__tanggalAkhir = tanggal_akhir

    def getId(self) -> str:
        return self.__idAnggaran

    def getKategori(self) -> Kategori:
        return self.__kategori

    def getBatasNominal(self) -> float:
        return self.__batasNominal

    def getPeriode(self) -> tuple[date, date]:
        return self.__tanggalMulai, self.__tanggalAkhir

    def hitungTerpakai(self, daftar_transaksi: list[Transaksi]) -> float:
        total = 0.0
        for trx in daftar_transaksi:
            if (
                trx.isAktif()
                and isinstance(trx, Pengeluaran)
                and trx.getKategori().getId() == self.__kategori.getId()
                and self.__tanggalMulai <= trx.getTanggal() <= self.__tanggalAkhir
            ):
                total += trx.getNominal()
        return total

    def hitungSisa(self, daftar_transaksi: list[Transaksi]) -> float:
        return self.__batasNominal - self.hitungTerpakai(daftar_transaksi)

    def cekBatas(self, daftar_transaksi: list[Transaksi]) -> bool:
        """Mengembalikan True jika terpakai >= 80% atau melewati batas anggaran."""
        terpakai = self.hitungTerpakai(daftar_transaksi)
        return terpakai >= 0.8 * self.__batasNominal

    def evaluasiPeringatan(self, daftar_transaksi: list[Transaksi]) -> Peringatan | None:
        terpakai = self.hitungTerpakai(daftar_transaksi)
        rasio = terpakai / self.__batasNominal
        nama_kat = self.__kategori.getNama()
        if rasio > 1.0:
            pesan = (
                f"Anggaran kategori '{nama_kat}' TERLAMPAUI! "
                f"Terpakai Rp{terpakai:,.0f} dari batas Rp{self.__batasNominal:,.0f}."
            )
            return Peringatan(f"WRN-{uuid.uuid4().hex[:6].upper()}", pesan, datetime.now())
        if rasio >= 0.8:
            persen = rasio * 100
            pesan = (
                f"Anggaran kategori '{nama_kat}' mendekati batas ({persen:.0f}%). "
                f"Sisa Rp{self.hitungSisa(daftar_transaksi):,.0f}."
            )
            return Peringatan(f"WRN-{uuid.uuid4().hex[:6].upper()}", pesan, datetime.now())
        return None

    def to_dict(self) -> dict:
        return {
            "idAnggaran": self.__idAnggaran,
            "idKategori": self.__kategori.getId(),
            "batasNominal": self.__batasNominal,
            "tanggalMulai": self.__tanggalMulai.isoformat(),
            "tanggalAkhir": self.__tanggalAkhir.isoformat(),
        }


class Pengingat:
    """Mengingatkan pengguna untuk mencatat pengeluaran pada jam tertentu."""

    def __init__(self, id_pengingat: str, jam: time, aktif: bool = True) -> None:
        self.__idPengingat = id_pengingat
        self.__jam = jam
        self.__aktif = aktif

    def getId(self) -> str:
        return self.__idPengingat

    def getJam(self) -> time:
        return self.__jam

    def isAktif(self) -> bool:
        return self.__aktif

    def setJam(self, jam_baru: time) -> None:
        self.__jam = jam_baru

    def aktifkan(self) -> None:
        self.__aktif = True

    def nonaktifkan(self) -> None:
        self.__aktif = False

    def kirimPengingat(self) -> str | None:
        if not self.__aktif:
            return None
        sekarang = datetime.now().time()
        status_waktu = (
            "Sudah waktunya mencatat pengeluaran hari ini!"
            if sekarang >= self.__jam
            else f"Jadwal pengingat harian pukul {self.__jam.strftime('%H:%M')}."
        )
        pesan = f"[PENGINGAT] {status_waktu}"
        print(pesan)
        return pesan

    def to_dict(self) -> dict:
        return {
            "idPengingat": self.__idPengingat,
            "jam": self.__jam.strftime("%H:%M"),
            "aktif": self.__aktif,
        }


# ==============================================================================
# 4. CLASS LAPORAN
# ==============================================================================
class Laporan:
    """Menghitung saldo dan total per kategori, lalu menampilkan laporan keuangan."""

    def __init__(
        self,
        jenis: str,
        tanggal_mulai: date,
        tanggal_akhir: date,
    ) -> None:
        self.__jenis = jenis.lower()
        self.__tanggalMulai = tanggal_mulai
        self.__tanggalAkhir = tanggal_akhir

    def _filter_transaksi(self, daftar_transaksi: list[Transaksi]) -> list[Transaksi]:
        return [
            trx
            for trx in daftar_transaksi
            if trx.isAktif() and self.__tanggalMulai <= trx.getTanggal() <= self.__tanggalAkhir
        ]

    def hitungSaldo(self, daftar_transaksi: list[Transaksi]) -> float:
        total_masuk = 0.0
        total_keluar = 0.0
        for trx in self._filter_transaksi(daftar_transaksi):
            if isinstance(trx, Pemasukan):
                total_masuk += trx.getNominal()
            elif isinstance(trx, Pengeluaran):
                total_keluar += trx.getNominal()
        return total_masuk - total_keluar

    def hitungPerKategori(self, daftar_transaksi: list[Transaksi]) -> dict[str, float]:
        ringkasan: dict[str, float] = {}
        for trx in self._filter_transaksi(daftar_transaksi):
            if isinstance(trx, Pengeluaran):
                nama_kat = trx.getKategori().getNama()
                ringkasan[nama_kat] = ringkasan.get(nama_kat, 0.0) + trx.getNominal()
        return ringkasan

    def tampilkan(self, daftar_transaksi: list[Transaksi]) -> None:
        transaksi_periode = self._filter_transaksi(daftar_transaksi)
        total_masuk = sum(
            t.getNominal() for t in transaksi_periode if isinstance(t, Pemasukan)
        )
        total_keluar = sum(
            t.getNominal() for t in transaksi_periode if isinstance(t, Pengeluaran)
        )
        saldo = self.hitungSaldo(daftar_transaksi)
        per_kategori = self.hitungPerKategori(daftar_transaksi)

        print("\n" + "=" * 56)
        print(
            f"LAPORAN KEUANGAN ({self.__jenis.upper()}) | "
            f"{self.__tanggalMulai.isoformat()} s.d. {self.__tanggalAkhir.isoformat()}"
        )
        print("=" * 56)
        print(f"Total Pemasukan   : Rp{total_masuk:,.0f}")
        print(f"Total Pengeluaran : Rp{total_keluar:,.0f}")
        print(f"Saldo Periode     : Rp{saldo:,.0f}")
        print("-" * 56)
        print("Pengeluaran per Kategori:")
        if not per_kategori:
            print("  (Belum ada pengeluaran pada periode ini)")
        else:
            for kat, nilai in per_kategori.items():
                print(f"  - {kat:<20}: Rp{nilai:,.0f}")
        print("=" * 56)


# ==============================================================================
# 5. CLASS PENGGUNA
# ==============================================================================
class Pengguna:
    """Menyimpan data akun dan menjalankan fitur utama sistem."""

    def __init__(
        self,
        id_pengguna: str,
        nama: str,
        email: str,
        password: str,
    ) -> None:
        self.__idPengguna = id_pengguna
        self.__nama = nama
        self.__email = email
        self.__password = password
        self.__daftarTransaksi: list[Transaksi] = []
        self.__daftarKategori: list[Kategori] = [
            Kategori("KAT-01", "Makanan & Minuman"),
            Kategori("KAT-02", "Transportasi"),
            Kategori("KAT-03", "Keperluan Kuliah"),
            Kategori("KAT-04", "Nongkrong & Hiburan"),
        ]
        self.__daftarAnggaran: list[Anggaran] = []
        self.__pengingat = Pengingat("PNG-01", time(20, 0), aktif=True)

    def getId(self) -> str:
        return self.__idPengguna

    def getNama(self) -> str:
        return self.__nama

    def getEmail(self) -> str:
        return self.__email

    def daftar(self) -> str:
        return f"Akun '{self.__nama}' ({self.__email}) berhasil didaftarkan."

    def login(self, email: str, password: str) -> bool:
        return self.__email.lower() == email.lower() and self.__password == password

    def getKategoriList(self) -> list[Kategori]:
        return self.__daftarKategori

    def cariKategoriById(self, id_kategori: str) -> Kategori | None:
        for kat in self.__daftarKategori:
            if kat.getId() == id_kategori:
                return kat
        return None

    def tambahKategori(self, nama_kategori: str) -> Kategori:
        id_kat = f"KAT-{len(self.__daftarKategori) + 1:02d}"
        kat = Kategori(id_kat, nama_kategori.strip())
        self.__daftarKategori.append(kat)
        return kat

    def hapusKategori(self, id_kategori: str) -> bool:
        for idx, kat in enumerate(self.__daftarKategori):
            if kat.getId() == id_kategori:
                self.__daftarKategori.pop(idx)
                return True
        return False

    def getTransaksiAktif(self) -> list[Transaksi]:
        return [t for t in self.__daftarTransaksi if t.isAktif()]

    def cariTransaksiById(self, id_trx: str) -> Transaksi | None:
        for trx in self.__daftarTransaksi:
            if trx.isAktif() and trx.getId() == id_trx:
                return trx
        return None

    def catatPemasukan(
        self,
        nominal: float,
        tanggal: date,
        catatan: str,
        sumber: str,
    ) -> Pemasukan:
        id_trx = f"IN-{len(self.__daftarTransaksi) + 1:03d}"
        pemasukan = Pemasukan(id_trx, nominal, tanggal, catatan, sumber)
        self.__daftarTransaksi.append(pemasukan)
        return pemasukan

    def catatPengeluaran(
        self,
        nominal: float,
        tanggal: date,
        catatan: str,
        kategori: Kategori,
    ) -> tuple[Pengeluaran, list[Peringatan]]:
        id_trx = f"OUT-{len(self.__daftarTransaksi) + 1:03d}"
        pengeluaran = Pengeluaran(id_trx, nominal, tanggal, catatan, kategori)
        self.__daftarTransaksi.append(pengeluaran)

        peringatan_muncul: list[Peringatan] = []
        for ang in self.__daftarAnggaran:
            if ang.getKategori().getId() == kategori.getId() and ang.cekBatas(self.__daftarTransaksi):
                wrn = ang.evaluasiPeringatan(self.__daftarTransaksi)
                if wrn is not None:
                    peringatan_muncul.append(wrn)
        return pengeluaran, peringatan_muncul

    def buatAnggaran(
        self,
        kategori: Kategori,
        batas_nominal: float,
        tanggal_mulai: date,
        tanggal_akhir: date,
    ) -> Anggaran:
        id_ang = f"ANG-{len(self.__daftarAnggaran) + 1:02d}"
        anggaran = Anggaran(id_ang, kategori, batas_nominal, tanggal_mulai, tanggal_akhir)
        self.__daftarAnggaran.append(anggaran)
        return anggaran

    def getDaftarAnggaran(self) -> list[Anggaran]:
        return self.__daftarAnggaran

    def getPengingat(self) -> Pengingat:
        return self.__pengingat

    def hitungSaldoTotal(self) -> float:
        masuk = sum(
            t.getNominal() for t in self.getTransaksiAktif() if isinstance(t, Pemasukan)
        )
        keluar = sum(
            t.getNominal() for t in self.getTransaksiAktif() if isinstance(t, Pengeluaran)
        )
        return masuk - keluar

    def lihatLaporan(self, jenis: str, tanggal_acuan: date | None = None) -> Laporan:
        acuan = tanggal_acuan or date.today()
        jenis_lower = jenis.lower()
        if jenis_lower == "harian":
            mulai, akhir = acuan, acuan
        elif jenis_lower == "mingguan":
            mulai = acuan - timedelta(days=acuan.weekday())
            akhir = mulai + timedelta(days=6)
        elif jenis_lower == "bulanan":
            mulai = acuan.replace(day=1)
            if acuan.month == 12:
                akhir = acuan.replace(day=31)
            else:
                akhir = acuan.replace(month=acuan.month + 1, day=1) - timedelta(days=1)
        else:
            raise ValueError("Jenis laporan harus 'harian', 'mingguan', atau 'bulanan'.")

        laporan = Laporan(jenis_lower, mulai, akhir)
        laporan.tampilkan(self.__daftarTransaksi)
        return laporan

    def to_dict(self) -> dict:
        return {
            "idPengguna": self.__idPengguna,
            "nama": self.__nama,
            "email": self.__email,
            "password": self.__password,
            "kategori": [k.to_dict() for k in self.__daftarKategori],
            "transaksi": [t.to_dict() for t in self.getTransaksiAktif()],
            "anggaran": [a.to_dict() for a in self.__daftarAnggaran],
            "pengingat": self.__pengingat.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Pengguna":
        user = cls(
            data["idPengguna"],
            data["nama"],
            data["email"],
            data["password"],
        )
        user.__daftarKategori = [
            Kategori(k["idKategori"], k["namaKategori"]) for k in data.get("kategori", [])
        ]
        user.__daftarTransaksi = []
        for t in data.get("transaksi", []):
            tgl = date.fromisoformat(t["tanggal"])
            if t["tipe"] == "pemasukan":
                user.__daftarTransaksi.append(
                    Pemasukan(t["idTransaksi"], t["nominal"], tgl, t["catatan"], t["sumber"])
                )
            elif t["tipe"] == "pengeluaran":
                kat = user.cariKategoriById(t["idKategori"]) or Kategori(
                    t["idKategori"], "Lainnya"
                )
                user.__daftarTransaksi.append(
                    Pengeluaran(t["idTransaksi"], t["nominal"], tgl, t["catatan"], kat)
                )
        user.__daftarAnggaran = []
        for a in data.get("anggaran", []):
            kat = user.cariKategoriById(a["idKategori"])
            if kat:
                user.__daftarAnggaran.append(
                    Anggaran(
                        a["idAnggaran"],
                        kat,
                        a["batasNominal"],
                        date.fromisoformat(a["tanggalMulai"]),
                        date.fromisoformat(a["tanggalAkhir"]),
                    )
                )
        if "pengingat" in data:
            jam_str = data["pengingat"]["jam"]
            jam_obj = datetime.strptime(jam_str, "%H:%M").time()
            user.__pengingat = Pengingat(
                data["pengingat"]["idPengingat"],
                jam_obj,
                data["pengingat"]["aktif"],
            )
        return user


# ==============================================================================
# 6. PENYIMPANAN FILE JSON (TANPA DATABASE, SESUAI BATASAN MASALAH)
# ==============================================================================
DATA_FILE = "data_keuangan_maba.json"


def muat_pengguna(filepath: str = DATA_FILE) -> list[Pengguna]:
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return [Pengguna.from_dict(item) for item in raw]


def simpan_pengguna(daftar_pengguna: list[Pengguna], filepath: str = DATA_FILE) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump([u.to_dict() for u in daftar_pengguna], f, indent=2, ensure_ascii=False)


# ==============================================================================
# 7. ANTARMUKA CONSOLE (CLI)
# ==============================================================================
def input_password(prompt: str = "Password: ") -> str:
    """Menyembunyikan password saat diketik (KNF-02) dengan fallback non-TTY."""
    if sys.stdin.isatty():
        return getpass.getpass(prompt)
    return input(prompt)


def input_tanggal(prompt: str = "Tanggal (YYYY-MM-DD, kosong=hari ini): ") -> date:
    teks = input(prompt).strip()
    if not teks:
        return date.today()
    return date.fromisoformat(teks)


def pilih_kategori(pengguna: Pengguna) -> Kategori | None:
    daftar = pengguna.getKategoriList()
    if not daftar:
        print("Belum ada kategori. Silakan tambah kategori terlebih dahulu.")
        return None
    print("\nDaftar Kategori:")
    for idx, kat in enumerate(daftar, start=1):
        print(f"  {idx}. [{kat.getId()}] {kat.getNama()}")
    try:
        pilihan = int(input("Pilih nomor kategori: "))
        if 1 <= pilihan <= len(daftar):
            return daftar[pilihan - 1]
    except ValueError:
        pass
    print("Pilihan kategori tidak valid.")
    return None


def menu_kelola_kategori(pengguna: Pengguna) -> None:
    while True:
        print("\n--- Kelola Kategori ---")
        for kat in pengguna.getKategoriList():
            print(f"  - {kat.getId()}: {kat.getNama()}")
        print("1. Tambah Kategori")
        print("2. Ubah Nama Kategori")
        print("3. Hapus Kategori")
        print("0. Kembali")
        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            nama = input("Nama kategori baru: ").strip()
            if nama:
                kat = pengguna.tambahKategori(nama)
                print(f"Kategori '{kat.getNama()}' ditambahkan.")
        elif pilih == "2":
            kat = pilih_kategori(pengguna)
            if kat:
                nama_baru = input("Nama kategori baru: ").strip()
                kat.setNama(nama_baru)
                print("Nama kategori diperbarui.")
        elif pilih == "3":
            kat = pilih_kategori(pengguna)
            if kat and pengguna.hapusKategori(kat.getId()):
                print("Kategori dihapus.")
        elif pilih == "0":
            break


def menu_kelola_transaksi(pengguna: Pengguna) -> None:
    daftar = pengguna.getTransaksiAktif()
    if not daftar:
        print("\nBelum ada transaksi yang tercatat.")
        return
    print("\n--- Daftar Transaksi ---")
    for trx in daftar:
        print(" ", trx.info())

    print("\n1. Ubah Transaksi")
    print("2. Hapus Transaksi")
    print("0. Kembali")
    aksi = input("Pilih aksi: ").strip()
    if aksi not in {"1", "2"}:
        return

    id_trx = input("Masukkan ID Transaksi (misal IN-001 / OUT-002): ").strip().upper()
    trx = pengguna.cariTransaksiById(id_trx)
    if not trx:
        print("Transaksi tidak ditemukan.")
        return

    if aksi == "1":
        try:
            nominal = float(input("Nominal baru (Rp): "))
            tgl = input_tanggal()
            catatan = input("Catatan baru: ").strip()
            if isinstance(trx, Pemasukan):
                sumber = input("Sumber baru (kosong jika tetap): ").strip()
                trx.ubah(nominal, tgl, catatan, sumber or None)
            elif isinstance(trx, Pengeluaran):
                print("Pilih kategori baru (atau tekan Enter/0 untuk tetap):")
                kat = pilih_kategori(pengguna)
                trx.ubah(nominal, tgl, catatan, kat)
            print("Transaksi berhasil diubah.")
        except ValueError as err:
            print(f"Input tidak valid: {err}")
    elif aksi == "2":
        trx.hapus()
        print("Transaksi berhasil dihapus.")


def menu_utama(pengguna: Pengguna, semua_pengguna: list[Pengguna]) -> None:
    print(f"\nSelamat datang, {pengguna.getNama()}!")
    pengguna.getPengingat().kirimPengingat()

    while True:
        print("\n=== MENU SISTEM PENCATATAN KEUANGAN ===")
        print(f"Saldo Saat Ini: Rp{pengguna.hitungSaldoTotal():,.0f}")
        print("1. Catat Pemasukan")
        print("2. Catat Pengeluaran")
        print("3. Lihat / Ubah / Hapus Transaksi")
        print("4. Kelola Kategori")
        print("5. Tetapkan Anggaran")
        print("6. Cek Status Anggaran & Peringatan")
        print("7. Atur Pengingat Harian")
        print("8. Lihat Laporan (Harian / Mingguan / Bulanan)")
        print("0. Simpan & Logout")

        pilih = input("Pilih menu: ").strip()
        if pilih == "1":
            try:
                nominal = float(input("Nominal pemasukan (Rp): "))
                tgl = input_tanggal()
                sumber = input("Sumber dana (misal Orang Tua / Beasiswa): ").strip()
                catatan = input("Catatan: ").strip()
                trx = pengguna.catatPemasukan(nominal, tgl, catatan, sumber)
                print("Tersimpan:", trx.info())
            except ValueError as err:
                print(f"Gagal mencatat pemasukan: {err}")

        elif pilih == "2":
            kat = pilih_kategori(pengguna)
            if kat:
                try:
                    nominal = float(input("Nominal pengeluaran (Rp): "))
                    tgl = input_tanggal()
                    catatan = input("Catatan: ").strip()
                    trx, warnings = pengguna.catatPengeluaran(nominal, tgl, catatan, kat)
                    print("Tersimpan:", trx.info())
                    for wrn in warnings:
                        wrn.kirimPeringatan()
                except ValueError as err:
                    print(f"Gagal mencatat pengeluaran: {err}")

        elif pilih == "3":
            menu_kelola_transaksi(pengguna)

        elif pilih == "4":
            menu_kelola_kategori(pengguna)

        elif pilih == "5":
            kat = pilih_kategori(pengguna)
            if kat:
                try:
                    batas = float(input("Batas nominal anggaran (Rp): "))
                    mulai = input_tanggal("Tanggal mulai (YYYY-MM-DD, kosong=hari ini): ")
                    akhir = input_tanggal("Tanggal akhir (YYYY-MM-DD, kosong=hari ini): ")
                    ang = pengguna.buatAnggaran(kat, batas, mulai, akhir)
                    print(
                        f"Anggaran [{ang.getId()}] untuk '{kat.getNama()}' "
                        f"sebesar Rp{batas:,.0f} berhasil dibuat."
                    )
                except ValueError as err:
                    print(f"Gagal membuat anggaran: {err}")

        elif pilih == "6":
            daftar_ang = pengguna.getDaftarAnggaran()
            if not daftar_ang:
                print("\nBelum ada anggaran yang ditetapkan.")
            else:
                print("\n--- Status Anggaran ---")
                for ang in daftar_ang:
                    terpakai = ang.hitungTerpakai(pengguna.getTransaksiAktif())
                    sisa = ang.hitungSisa(pengguna.getTransaksiAktif())
                    print(
                        f"  [{ang.getId()}] {ang.getKategori().getNama()} | "
                        f"Batas: Rp{ang.getBatasNominal():,.0f} | "
                        f"Terpakai: Rp{terpakai:,.0f} | Sisa: Rp{sisa:,.0f}"
                    )
                    wrn = ang.evaluasiPeringatan(pengguna.getTransaksiAktif())
                    if wrn:
                        wrn.kirimPeringatan()

        elif pilih == "7":
            pg = pengguna.getPengingat()
            print(
                f"\nStatus Pengingat: {'Aktif' if pg.isAktif() else 'Nonaktif'} "
                f"(Jam {pg.getJam().strftime('%H:%M')})"
            )
            print("1. Aktifkan  2. Nonaktifkan  3. Ubah Jam  0. Kembali")
            sub = input("Pilih: ").strip()
            if sub == "1":
                pg.aktifkan()
                print("Pengingat diaktifkan.")
            elif sub == "2":
                pg.nonaktifkan()
                print("Pengingat dinonaktifkan.")
            elif sub == "3":
                try:
                    jam_str = input("Masukkan jam baru (HH:MM): ").strip()
                    pg.setJam(datetime.strptime(jam_str, "%H:%M").time())
                    print("Jam pengingat diperbarui.")
                except ValueError:
                    print("Format jam harus HH:MM (contoh: 20:00).")

        elif pilih == "8":
            jenis = input("Jenis laporan (harian / mingguan / bulanan): ").strip()
            try:
                pengguna.lihatLaporan(jenis)
            except ValueError as err:
                print(err)

        elif pilih == "0":
            simpan_pengguna(semua_pengguna)
            print("Data disimpan. Sampai jumpa!")
            break

        simpan_pengguna(semua_pengguna)


def main() -> None:
    semua_pengguna = muat_pengguna()
    while True:
        print("\n=== SISTEM PENCATATAN KEUANGAN MAHASISWA BARU ===")
        print("1. Daftar Akun Baru")
        print("2. Login")
        print("0. Keluar")
        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            nama = input("Nama lengkap: ").strip()
            email = input("Email: ").strip()
            if any(u.getEmail().lower() == email.lower() for u in semua_pengguna):
                print("Email sudah terdaftar.")
                continue
            password = input_password("Password: ")
            id_user = f"USR-{len(semua_pengguna) + 1:03d}"
            user = Pengguna(id_user, nama, email, password)
            semua_pengguna.append(user)
            simpan_pengguna(semua_pengguna)
            print(user.daftar())

        elif pilih == "2":
            email = input("Email: ").strip()
            password = input_password("Password: ")
            cocok = next((u for u in semua_pengguna if u.login(email, password)), None)
            if cocok:
                menu_utama(cocok, semua_pengguna)
            else:
                print("Email atau password salah.")

        elif pilih == "0":
            print("Keluar dari aplikasi.")
            break


if __name__ == "__main__":
    main()