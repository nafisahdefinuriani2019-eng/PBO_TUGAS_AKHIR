import sys
from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtWidgets import QTableWidgetItem, QHeaderView, QMenu
from PyQt6.QtGui import QColor
from PyQt6.QtCore import QDate

# Mengimpor modul sesuai dengan nama kelas dashboard_ui.py milikmu (Ui_lbl_inc)
from dashboard_ui import Ui_lbl_inc  
from model_keuangan import TransaksiPemasukan, TransaksiPengeluaran, Dompet
from database_helper import DatabaseHelper

class AppKeuangan(QtWidgets.QWidget, Ui_lbl_inc): 
    def __init__(self):
        super().__init__()
        self.setupUi(self) # Memasang UI asli hasil konversi Qt Designer
        
        # === REVISI 1: MEMPERBAIKI TEKS KEPOTONG ===
        # Otomatis mencari semua komponen teks Label dan memaksa ukurannya melebar pas
        for label in self.findChildren(QtWidgets.QLabel):
            label.adjustSize()
        
        # Pewarnaan CSS tema pink pastel agar cantik dan profesional (Bab 11)
        self.setStyleSheet("""
            QWidget { background: #FFEbee; font-family: 'Segoe UI'; font-size: 14px; color: #880E4F; }
            QPushButton { background: #F8BBD0; border: none; border-radius: 6px; padding: 8px; font-weight: bold; color: #880E4F; }
            QPushButton:hover { background: #F48FB1; }
            QLineEdit, QComboBox, QDateEdit, QTableWidget { background: white; border: 1px solid #F8BBD0; border-radius: 6px; padding: 5px; color: #333; }
            QHeaderView::section { background-color: #F8BBD0; font-weight: bold; color: #880E4F; border: none; }
        """)
        
        # Mengatur placeholder text di dalam kotak sebagai petunjuk samar bawaan
        self.in_ket.setPlaceholderText("Contoh: Beli bensin")
        self.in_nom.setPlaceholderText("Contoh: 50000")
        
        # Konfigurasi Table Widget agar rapi melebar otomatis mengikuti ukuran window
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Hari, Tanggal", "Keterangan", "Kategori", "Nominal"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # Inisialisasi komponen pendukung (SOLID Principles)
        self.db = DatabaseHelper()
        self.dompet = Dompet()
        
        # Format Tanggal awal bawaan hari ini
        self.in_tgl.setDate(QDate.currentDate())
        self.in_tgl.setCalendarPopup(True)
        self.in_tgl.setDisplayFormat("dd/MM/yyyy")
        
        # Menghubungkan klik tombol ke fungsi logika (Signal & Slot - Bab 9)
        self.btn_simpan.clicked.connect(self.proses_simpan)
        
        # === REVISI 2: AKTIFKAN KLIK KANAN PADA TABEL ===
        self.table.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.tampilkan_menu_hapus)
        
        # Sinkronisasi data dari database saat pertama kali aplikasi dijalankan
        self.sinkronisasi_data_dari_db()

    def sinkronisasi_data_dari_db(self):
        self.dompet = Dompet()
        self.table.setRowCount(0)
        semua_transaksi = self.db.muat_semua_transaksi()
        
        for t in semua_transaksi:
            self.dompet.tambah_transaksi(t)
            self.tampilkan_ke_tabel_gui(t)
            
        self.update_kartu_informasi()

    def proses_simpan(self):
        ket = self.in_ket.text().strip()
        nom_raw = self.in_nom.text().strip().replace(".", "")
        kat = self.cmb_kat.currentText()

        if not ket or not nom_raw.isdigit(): 
            return
            
        nom = int(nom_raw)
        
        qdate = self.in_tgl.date()
        hari_id = {"Monday":"Senin", "Tuesday":"Selasa", "Wednesday":"Rabu", "Thursday":"Kamis", "Friday":"Jumat", "Saturday":"Sabtu", "Sunday":"Minggu"}.get(qdate.toString("dddd"), qdate.toString("dddd"))
        tgl_lengkap = f"{hari_id}, {qdate.toString('dd/MM/yyyy')}"

        # Jalankan penyimpanan ke DB SQLite (Bab 10)
        self.db.simpan_ke_db(tgl_lengkap, ket, kat, nom)
        self.sinkronisasi_data_dari_db()

        # Bersihkan form inputan setelah berhasil menyimpan
        self.in_ket.clear()
        self.in_nom.clear()

    def tampilkan_ke_tabel_gui(self, t):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(t.get_tanggal()))
        self.table.setItem(row, 1, QTableWidgetItem(t.get_keterangan()))
        self.table.setItem(row, 2, QTableWidgetItem(t.get_kategori()))
        
        if t.get_kategori() == "Pemasukan":
            sign, warna = "+ ", "#2E7D32"
        else:
            sign, warna = "- ", "#C62828"
            
        item_nom = QTableWidgetItem(f"{sign}Rp {abs(t.dapatkan_nilai()):,}")
        item_nom.setForeground(QColor(warna))
        self.table.setItem(row, 3, item_nom)

    def update_kartu_informasi(self):
        saldo = self.dompet.get_saldo()
        pemasukan = self.dompet.get_total_pemasukan()
        pengeluaran = self.dompet.get_total_pengeluaran()

        self.lbl_inc_2.setText(f"Total Pemasukan: Rp {pemasukan:,}")
        self.lbl_inc_2.adjustSize()
        
        self.lbl_exp.setText(f"Total Pengeluaran: Rp {pengeluaran:,}")
        self.lbl_exp.adjustSize()
        
        if saldo >= 0:
            self.lbl_saldo.setText(f"Saldo Utama: Rp {saldo:,}")
        else:
            self.lbl_saldo.setText(f"Saldo Utama: - Rp {abs(saldo):,}")
        self.lbl_saldo.adjustSize()

    # === REVISI 3: LOGIKA PENGHAPUSAN RIWAYAT ===
    def tampilkan_menu_hapus(self, pos):
        menu = QMenu()
        aksi_hapus = menu.addAction("Hapus Transaksi Ini")
        
        # Menampilkan pop-up tepat di kursor mouse saat klik kanan dilakukan (Signal & Slot)
        aksi_terpilih = menu.exec(self.table.viewport().mapToGlobal(pos))
        
        if aksi_terpilih == aksi_hapus:
            baris_terpilih = self.table.currentRow()
            if baris_terpilih != -1:
                # Mengambil data primer dari tabel sebagai target hapus query database
                tanggal = self.table.item(baris_terpilih, 0).text()
                keterangan = self.table.item(baris_terpilih, 1).text()
                
                # 1. Hapus baris data dari database SQLite secara permanen
                self.db.cursor.execute("""
                    DELETE FROM riwayat_transaksi 
                    WHERE tanggal = ? AND keterangan = ?
                """, (tanggal, keterangan))
                self.db.conn.commit()
                
                # 2. Segarkan dan hitung kembali seluruh saldo utama aplikasi
                self.sinkronisasi_data_dari_db()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = AppKeuangan()
    window.show()
    sys.exit(app.exec())