import sqlite3
from model_keuangan import TransaksiPemasukan, TransaksiPengeluaran

class DatabaseHelper:
    def __init__(self, db_name="keuangan.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.buat_tabel()

    def buat_tabel(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS riwayat_transaksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tanggal TEXT,
                keterangan TEXT,
                kategori TEXT,
                nominal INTEGER
            )
        """)
        self.conn.commit()

    def simpan_ke_db(self, tanggal, keterangan, kategori, nominal):
        self.cursor.execute("""
            INSERT INTO riwayat_transaksi (tanggal, keterangan, kategori, nominal)
            VALUES (?, ?, ?, ?)
        """, (tanggal, keterangan, kategori, nominal))
        self.conn.commit()

    def muat_semua_transaksi(self):
        self.cursor.execute("SELECT tanggal, keterangan, kategori, nominal FROM riwayat_transaksi")
        baris_data = self.cursor.fetchall()
        
        daftar_objek = []
        for tgl, ket, kat, nom in baris_data:
            if kat == "Pemasukan":
                daftar_objek.append(TransaksiPemasukan(tgl, ket, nom))
            else:
                daftar_objek.append(TransaksiPengeluaran(tgl, ket, nom))
        return daftar_objek