import tempfile
import unittest
from pathlib import Path

from src.pedidos_compra import (
    PedidoCompra,
    guardar_pedido,
    inicializar_db,
    listar_pedidos,
    validar_cuit,
    validar_pedido,
)


class PedidosCompraTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        inicializar_db(self.db_path)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_validar_cuit(self):
        self.assertTrue(validar_cuit("30-71677889-0"))
        self.assertFalse(validar_cuit("30-71677889-1"))

    def test_guardar_y_listar_pedido(self):
        pedido = PedidoCompra(
            numero_pedido="OC-1",
            fecha="2026-02-19",
            razon_social_comprador="Comprador SA",
            cuit_comprador="30-71677889-0",
            razon_social_proveedor="Proveedor SRL",
            cuit_proveedor="30-70721600-6",
            condicion_iva="Responsable Inscripto",
            moneda="ARS",
            subtotal=100.0,
            iva=21.0,
            total=121.0,
        )
        errores = validar_pedido(pedido)
        self.assertEqual(errores, [])

        guardar_pedido(pedido, self.db_path)
        pedidos = list(listar_pedidos(self.db_path))

        self.assertEqual(len(pedidos), 1)
        self.assertEqual(pedidos[0]["numero_pedido"], "OC-1")

    def test_no_permite_total_inconsistente(self):
        pedido = PedidoCompra(
            numero_pedido="OC-2",
            fecha="2026-02-19",
            razon_social_comprador="Comprador SA",
            cuit_comprador="30-71677889-0",
            razon_social_proveedor="Proveedor SRL",
            cuit_proveedor="30-70721600-6",
            condicion_iva="Responsable Inscripto",
            moneda="ARS",
            subtotal=100.0,
            iva=21.0,
            total=122.0,
        )

        with self.assertRaises(ValueError):
            guardar_pedido(pedido, self.db_path)


if __name__ == "__main__":
    unittest.main()
