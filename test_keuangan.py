import unittest
# Kita import kelas yang akan kita buat nanti
from model_keuangan import TransaksiPemasukan, TransaksiPengeluaran, Dompet

class TestPengelolaKeuangan(unittest.TestCase):
    def setUp(self):
        self.dompet = Dompet()

    def test_pemasukan_harus_menambah_saldo(self):
        t1 = TransaksiPemasukan("15/06/2026", "Gaji", 5000000)
        self.dompet.tambah_transaksi(t1)
        self.assertEqual(self.dompet.get_saldo(), 5000000)

    def test_pengeluaran_harus_mengurangi_saldo(self):
        t1 = TransaksiPemasukan("15/06/2026", "Gaji", 5000000)
        t2 = TransaksiPengeluaran("16/06/2026", "Makan", 50000)
        self.dompet.tambah_transaksi(t1)
        self.dompet.tambah_transaksi(t2)
        self.assertEqual(self.dompet.get_saldo(), 4950000)

if __name__ == "__main__":
    unittest.main()