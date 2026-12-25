import json, unittest
from pathlib import Path
from simular_pedido import procesar_pedido

class TestSimuladorPedido(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(Path(__file__).with_name("ejemplo_pedido.json").read_text(encoding="utf-8"))
    def test_pedido_valido(self):
        r = procesar_pedido(self.base)
        self.assertEqual(r["codigo_pedido"], "SHOP-1001")
        self.assertEqual(r["unidades_totales"], 3)
        self.assertFalse(r["requiere_revision_manual"])
    def test_monto_alto(self):
        self.base["total_price"] = "450000.00"
        self.assertTrue(procesar_pedido(self.base)["requiere_revision_manual"])
    def test_email_invalido(self):
        self.base["customer"]["email"] = "mal"
        with self.assertRaises(ValueError): procesar_pedido(self.base)
    def test_cantidad_invalida(self):
        self.base["line_items"][0]["quantity"] = 0
        with self.assertRaises(ValueError): procesar_pedido(self.base)

if __name__ == "__main__":
    unittest.main()