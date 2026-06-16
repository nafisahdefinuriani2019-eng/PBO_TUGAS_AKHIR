# === BAB 1 & 2: Class, Object & Encapsulation ===
class Transaksi:
    def __init__(self, tanggal, keterangan, nominal):
        self._tanggal = tanggal          
        self._keterangan = keterangan
        self._nominal = nominal

    def get_tanggal(self): return self._tanggal
    def get_keterangan(self): return self._keterangan
    
    def dapatkan_nilai(self):
        pass

    def get_kategori(self):
        pass

# === BAB 4: Inheritance ===
class TransaksiPemasukan(Transaksi):
    def get_kategori(self): 
        return "Pemasukan"

    # === BAB 3: Polymorphism ===
    def dapatkan_nilai(self):
        return self._nominal  

class TransaksiPengeluaran(Transaksi):
    def get_kategori(self): 
        return "Pengeluaran"

    # === BAB 3: Polymorphism ===
    def dapatkan_nilai(self):
        return -self._nominal 

# === BAB 6: SOLID (Single Responsibility) ===
class Dompet:
    def __init__(self):
        self._daftar_transaksi = []

    def tambah_transaksi(self, transaksi: Transaksi):
        self._daftar_transaksi.append(transaksi)

    def get_saldo(self):
        return sum(t.dapatkan_nilai() for t in self._daftar_transaksi)

    def get_total_pemasukan(self):
        return sum(t.dapatkan_nilai() for t in self._daftar_transaksi if t.get_kategori() == "Pemasukan")

    def get_total_pengeluaran(self):
        return abs(sum(t.dapatkan_nilai() for t in self._daftar_transaksi if t.get_kategori() == "Pengeluaran"))