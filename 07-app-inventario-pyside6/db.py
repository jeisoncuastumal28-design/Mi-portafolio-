"""Capa de persistencia SQLite para la aplicación piloto de inventario."""
from __future__ import annotations
import csv, sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

class InventarioDB:
    def __init__(self, db_path: str | Path = "inventario.db") -> None:
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                categoria TEXT NOT NULL,
                precio REAL NOT NULL CHECK (precio >= 0),
                stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
                stock_minimo INTEGER NOT NULL DEFAULT 5 CHECK (stock_minimo >= 0),
                actualizado_en TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS movimientos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,
                tipo TEXT NOT NULL CHECK (tipo IN ('entrada', 'salida')),
                cantidad INTEGER NOT NULL CHECK (cantidad > 0),
                motivo TEXT NOT NULL,
                creado_en TEXT NOT NULL,
                FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE
            );
        """)
        self.conn.commit()

    def _now(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _validar(self, sku: str, nombre: str, categoria: str, precio: float, stock: int, stock_minimo: int):
        s, n, c = sku.strip().upper(), nombre.strip(), categoria.strip() or "General"
        if not s or not n:
            raise ValueError("El SKU y el nombre son obligatorios.")
        if precio < 0 or stock < 0 or stock_minimo < 0:
            raise ValueError("Precio y stock no pueden ser negativos.")
        return s, n, c, round(float(precio), 2), int(stock), int(stock_minimo)

    def agregar_producto(self, sku: str, nombre: str, categoria: str, precio: float, stock: int, stock_minimo: int = 5) -> int:
        vals = self._validar(sku, nombre, categoria, precio, stock, stock_minimo)
        now = self._now()
        try:
            cur = self.conn.execute(
                "INSERT INTO productos (sku, nombre, categoria, precio, stock, stock_minimo, actualizado_en) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (*vals, now),
            )
            pid = int(cur.lastrowid)
            if vals[4] > 0:
                self.conn.execute(
                    "INSERT INTO movimientos (producto_id, tipo, cantidad, motivo, creado_en) VALUES (?, 'entrada', ?, 'Stock inicial', ?)",
                    (pid, vals[4], now),
                )
            self.conn.commit()
            return pid
        except sqlite3.IntegrityError as exc:
            self.conn.rollback()
            raise ValueError(f"Ya existe un producto con SKU '{vals[0]}'.") from exc

    def actualizar_producto(self, producto_id: int, sku: str, nombre: str, categoria: str, precio: float, stock: int, stock_minimo: int) -> None:
        vals = self._validar(sku, nombre, categoria, precio, stock, stock_minimo)
        try:
            cur = self.conn.execute(
                "UPDATE productos SET sku=?, nombre=?, categoria=?, precio=?, stock=?, stock_minimo=?, actualizado_en=? WHERE id=?",
                (*vals, self._now(), producto_id),
            )
            if cur.rowcount == 0:
                raise ValueError("Producto no encontrado.")
            self.conn.commit()
        except sqlite3.IntegrityError as exc:
            self.conn.rollback()
            raise ValueError(f"Ya existe otro producto con SKU '{vals[0]}'.") from exc

    def registrar_movimiento(self, producto_id: int, tipo: str, cantidad: int, motivo: str) -> int:
        if tipo not in ("entrada", "salida") or cantidad <= 0:
            raise ValueError("Tipo o cantidad de movimiento inválidos.")
        row = self.conn.execute("SELECT stock FROM productos WHERE id=?", (producto_id,)).fetchone()
        if not row:
            raise ValueError("Producto no encontrado.")
        nuevo = int(row["stock"]) + (cantidad if tipo == "entrada" else -cantidad)
        if nuevo < 0:
            raise ValueError(f"Stock insuficiente (actual: {row['stock']}, solicitado: {cantidad}).")
        now = self._now()
        self.conn.execute("UPDATE productos SET stock=?, actualizado_en=? WHERE id=?", (nuevo, now, producto_id))
        self.conn.execute(
            "INSERT INTO movimientos (producto_id, tipo, cantidad, motivo, creado_en) VALUES (?, ?, ?, ?, ?)",
            (producto_id, tipo, int(cantidad), motivo.strip() or f"Movimiento de {tipo}", now),
        )
        self.conn.commit()
        return nuevo

    def eliminar_producto(self, producto_id: int) -> None:
        cur = self.conn.execute("DELETE FROM productos WHERE id=?", (producto_id,))
        if cur.rowcount == 0:
            raise ValueError("Producto no encontrado.")
        self.conn.commit()

    def listar_productos(self, busqueda: str = "", solo_stock_bajo: bool = False) -> list[dict[str, Any]]:
        q, params = "SELECT * FROM productos WHERE 1=1", []
        if busqueda.strip():
            like = f"%{busqueda.strip()}%"
            q += " AND (sku LIKE ? OR nombre LIKE ? OR categoria LIKE ?)"
            params.extend([like, like, like])
        if solo_stock_bajo:
            q += " AND stock <= stock_minimo"
        return [dict(r) for r in self.conn.execute(q + " ORDER BY nombre ASC", params).fetchall()]

    def resumen(self) -> dict[str, Any]:
        r = self.conn.execute(
            "SELECT COUNT(*) AS total, COALESCE(SUM(CASE WHEN stock<=stock_minimo THEN 1 ELSE 0 END),0) AS bajos, COALESCE(SUM(precio*stock),0) AS valor FROM productos"
        ).fetchone()
        return {"total_productos": int(r["total"]), "alertas_stock_bajo": int(r["bajos"]), "valor_total": round(float(r["valor"]), 2)}

    def exportar_csv(self, output_path: str | Path) -> int:
        filas = self.listar_productos()
        with Path(output_path).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "sku", "nombre", "categoria", "precio", "stock", "stock_minimo", "actualizado_en"])
            w.writeheader()
            w.writerows(filas)
        return len(filas)

    def close(self) -> None:
        self.conn.close()