import tempfile, unittest
from pathlib import Path
from db import InventarioDB

class TestInventarioDB(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = InventarioDB(Path(self.tmp.name) / "test.db")
    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()
    def test_crud_y_stock_bajo(self):
        pid = self.db.agregar_producto("sku-01", "Teclado mecánico", "Periféricos", 120.0, 4, 5)
        self.assertEqual(self.db.resumen()["alertas_stock_bajo"], 1)
        self.db.actualizar_producto(pid, "SKU-01", "Teclado RGB", "Periféricos", 130.0, 10, 5)
        self.assertEqual(self.db.resumen()["valor_total"], 1300.0)
        self.assertEqual(self.db.registrar_movimiento(pid, "salida", 3, "Venta demo"), 7)
        csv_p = Path(self.tmp.name) / "out.csv"
        self.assertEqual(self.db.exportar_csv(csv_p), 1)
        self.assertTrue(csv_p.exists())
        self.db.eliminar_producto(pid)
        self.assertEqual(self.db.resumen()["total_productos"], 0)
    def test_validaciones(self):
        pid = self.db.agregar_producto("A-1", "Mouse", "Accesorios", 50.0, 2, 3)
        with self.assertRaises(ValueError):
            self.db.agregar_producto("a-1", "Duplicado", "Accesorios", 10.0, 1, 1)
        with self.assertRaises(ValueError):
            self.db.registrar_movimiento(pid, "salida", 5, "Exceso")

if __name__ == "__main__":
    unittest.main()