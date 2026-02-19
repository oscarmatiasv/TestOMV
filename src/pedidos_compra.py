"""Software sencillo para cargar pedidos de compra con datos comunes en Argentina."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DB_PATH = Path("pedidos_compra.db")


@dataclass
class PedidoCompra:
    numero_pedido: str
    fecha: str
    razon_social_comprador: str
    cuit_comprador: str
    razon_social_proveedor: str
    cuit_proveedor: str
    condicion_iva: str
    moneda: str
    subtotal: float
    iva: float
    total: float
    observaciones: str = ""


def inicializar_db(db_path: Path = DB_PATH) -> None:
    """Crea la base SQLite si no existe."""
    con = sqlite3.connect(db_path)
    try:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS pedidos_compra (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_pedido TEXT NOT NULL UNIQUE,
                fecha TEXT NOT NULL,
                razon_social_comprador TEXT NOT NULL,
                cuit_comprador TEXT NOT NULL,
                razon_social_proveedor TEXT NOT NULL,
                cuit_proveedor TEXT NOT NULL,
                condicion_iva TEXT NOT NULL,
                moneda TEXT NOT NULL,
                subtotal REAL NOT NULL,
                iva REAL NOT NULL,
                total REAL NOT NULL,
                observaciones TEXT NOT NULL DEFAULT ''
            )
            """
        )
        con.commit()
    finally:
        con.close()


def validar_fecha(fecha: str) -> bool:
    """Valida fecha ISO (AAAA-MM-DD)."""
    try:
        dt.date.fromisoformat(fecha)
        return True
    except ValueError:
        return False


def limpiar_cuit(cuit: str) -> str:
    """Quita guiones y espacios de un CUIT."""
    return re.sub(r"[^0-9]", "", cuit)


def validar_cuit(cuit: str) -> bool:
    """Valida estructura y dígito verificador del CUIT argentino."""
    digitos = limpiar_cuit(cuit)
    if len(digitos) != 11 or not digitos.isdigit():
        return False

    factores = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
    suma = sum(int(d) * f for d, f in zip(digitos[:10], factores))
    resto = suma % 11
    verificador = 11 - resto
    if verificador == 11:
        verificador = 0
    elif verificador == 10:
        verificador = 9

    return verificador == int(digitos[-1])


def validar_pedido(pedido: PedidoCompra) -> list[str]:
    """Devuelve lista de errores de validación."""
    errores: list[str] = []

    if not validar_fecha(pedido.fecha):
        errores.append("La fecha debe tener formato AAAA-MM-DD.")
    if not validar_cuit(pedido.cuit_comprador):
        errores.append("El CUIT del comprador no es válido.")
    if not validar_cuit(pedido.cuit_proveedor):
        errores.append("El CUIT del proveedor no es válido.")
    if pedido.subtotal < 0 or pedido.iva < 0 or pedido.total < 0:
        errores.append("Los importes no pueden ser negativos.")

    total_esperado = round(pedido.subtotal + pedido.iva, 2)
    if round(pedido.total, 2) != total_esperado:
        errores.append("El total debe ser igual a subtotal + IVA.")

    if not pedido.numero_pedido.strip():
        errores.append("El número de pedido es obligatorio.")

    return errores


def guardar_pedido(pedido: PedidoCompra, db_path: Path = DB_PATH) -> None:
    """Guarda un pedido de compra válido en SQLite."""
    errores = validar_pedido(pedido)
    if errores:
        raise ValueError(" | ".join(errores))

    con = sqlite3.connect(db_path)
    try:
        con.execute(
            """
            INSERT INTO pedidos_compra (
                numero_pedido, fecha,
                razon_social_comprador, cuit_comprador,
                razon_social_proveedor, cuit_proveedor,
                condicion_iva, moneda,
                subtotal, iva, total,
                observaciones
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pedido.numero_pedido,
                pedido.fecha,
                pedido.razon_social_comprador,
                limpiar_cuit(pedido.cuit_comprador),
                pedido.razon_social_proveedor,
                limpiar_cuit(pedido.cuit_proveedor),
                pedido.condicion_iva,
                pedido.moneda,
                pedido.subtotal,
                pedido.iva,
                pedido.total,
                pedido.observaciones,
            ),
        )
        con.commit()
    finally:
        con.close()


def listar_pedidos(db_path: Path = DB_PATH) -> Iterable[dict]:
    """Lista pedidos guardados."""
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        filas = con.execute(
            "SELECT * FROM pedidos_compra ORDER BY fecha DESC, numero_pedido DESC"
        ).fetchall()
        for fila in filas:
            yield dict(fila)
    finally:
        con.close()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Gestión básica de pedidos de compra")
    sub = parser.add_subparsers(dest="comando", required=True)

    crear = sub.add_parser("crear", help="Cargar un pedido de compra")
    crear.add_argument("--numero-pedido", required=True)
    crear.add_argument("--fecha", required=True, help="Formato AAAA-MM-DD")
    crear.add_argument("--razon-social-comprador", required=True)
    crear.add_argument("--cuit-comprador", required=True)
    crear.add_argument("--razon-social-proveedor", required=True)
    crear.add_argument("--cuit-proveedor", required=True)
    crear.add_argument("--condicion-iva", required=True)
    crear.add_argument("--moneda", default="ARS")
    crear.add_argument("--subtotal", type=float, required=True)
    crear.add_argument("--iva", type=float, required=True)
    crear.add_argument("--total", type=float, required=True)
    crear.add_argument("--observaciones", default="")

    sub.add_parser("listar", help="Listar pedidos")
    return parser


def main() -> None:
    inicializar_db()
    parser = _parser()
    args = parser.parse_args()

    if args.comando == "crear":
        pedido = PedidoCompra(
            numero_pedido=args.numero_pedido,
            fecha=args.fecha,
            razon_social_comprador=args.razon_social_comprador,
            cuit_comprador=args.cuit_comprador,
            razon_social_proveedor=args.razon_social_proveedor,
            cuit_proveedor=args.cuit_proveedor,
            condicion_iva=args.condicion_iva,
            moneda=args.moneda,
            subtotal=args.subtotal,
            iva=args.iva,
            total=args.total,
            observaciones=args.observaciones,
        )
        guardar_pedido(pedido)
        print("Pedido guardado correctamente")

    if args.comando == "listar":
        for pedido in listar_pedidos():
            print(json.dumps(pedido, ensure_ascii=False))


if __name__ == "__main__":
    main()
