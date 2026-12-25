"""Interfaz gráfica PySide6 para gestión de inventario (proyecto piloto)."""
from __future__ import annotations
import sys
from typing import Any
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFileDialog, QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)
from db import InventarioDB

ESTILO = """
QMainWindow, QDialog { background: #f8fafc; color: #1f2937; }
QLabel#titulo { font-size: 20px; font-weight: 700; color: #1b2a4a; }
QLabel#kpiValor { font-size: 18px; font-weight: 700; color: #1b2a4a; }
QLabel#kpiTitulo { font-size: 11px; color: #475569; }
QWidget#kpiCard { background: #fff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px; }
QPushButton { background: #1b2a4a; color: #fff; border: none; border-radius: 4px; padding: 7px 12px; font-weight: 600; }
QPushButton#peligro { background: #991b1b; }
QPushButton#secundario { background: #475569; }
QHeaderView::section { background: #1b2a4a; color: #fff; padding: 6px; border: none; font-weight: 600; }
"""

class DialogoProducto(QDialog):
    def __init__(self, parent=None, datos: dict[str, Any] | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Editar producto" if datos else "Nuevo producto")
        lay = QFormLayout(self)
        self.sku = QLineEdit(datos["sku"] if datos else "")
        self.nombre = QLineEdit(datos["nombre"] if datos else "")
        self.cat = QLineEdit(datos["categoria"] if datos else "General")
        self.precio = QDoubleSpinBox(); self.precio.setRange(0, 999_999_999); self.precio.setDecimals(2)
        self.precio.setValue(float(datos["precio"]) if datos else 0.0)
        self.stock = QSpinBox(); self.stock.setRange(0, 1_000_000)
        self.stock.setValue(int(datos["stock"]) if datos else 0)
        self.minimo = QSpinBox(); self.minimo.setRange(0, 1_000_000)
        self.minimo.setValue(int(datos["stock_minimo"]) if datos else 5)
        for lbl, w in (("SKU:", self.sku), ("Nombre:", self.nombre), ("Categoría:", self.cat), ("Precio:", self.precio), ("Stock:", self.stock), ("Mínimo:", self.minimo)):
            lay.addRow(lbl, w)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
        lay.addRow(btns)

    def valores(self):
        return self.sku.text(), self.nombre.text(), self.cat.text(), self.precio.value(), self.stock.value(), self.minimo.value()

class DialogoMovimiento(QDialog):
    def __init__(self, nombre: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Movimiento: {nombre}")
        lay = QFormLayout(self)
        self.tipo = QComboBox(); self.tipo.addItems(["entrada", "salida"])
        self.cant = QSpinBox(); self.cant.setRange(1, 100_000)
        self.motivo = QLineEdit(); self.motivo.setPlaceholderText("Ej. Compra o venta")
        lay.addRow("Tipo:", self.tipo); lay.addRow("Cantidad:", self.cant); lay.addRow("Motivo:", self.motivo)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
        lay.addRow(btns)

    def valores(self):
        return self.tipo.currentText(), self.cant.value(), self.motivo.text()

class VentanaInventario(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.db = InventarioDB()
        self.setWindowTitle("Gestor de Inventario - Prototipo Piloto")
        self.resize(920, 540)
        self.setStyleSheet(ESTILO)
        self._ui()
        self.refrescar()

    def _ui(self) -> None:
        root = QWidget(); main = QVBoxLayout(root); main.setContentsMargins(16, 14, 16, 14)
        t = QLabel("Gestión de Inventario (PySide6 + SQLite)"); t.setObjectName("titulo")
        main.addWidget(t)
        kpis = QHBoxLayout()
        self.l_tot, self.l_bajo, self.l_val = QLabel("0"), QLabel("0"), QLabel("$0.00")
        for tit, val in (("Productos", self.l_tot), ("Stock bajo", self.l_bajo), ("Valor total", self.l_val)):
            c = QWidget(); c.setObjectName("kpiCard"); bl = QVBoxLayout(c)
            lt = QLabel(tit); lt.setObjectName("kpiTitulo"); val.setObjectName("kpiValor")
            bl.addWidget(lt); bl.addWidget(val); kpis.addWidget(c)
        main.addLayout(kpis)
        bar = QHBoxLayout()
        self.buscar = QLineEdit(); self.buscar.setPlaceholderText("Buscar por SKU, nombre o categoría...")
        self.buscar.textChanged.connect(self.refrescar)
        self.chk_bajo = QCheckBox("Solo stock bajo"); self.chk_bajo.stateChanged.connect(self.refrescar)
        bar.addWidget(self.buscar, 1); bar.addWidget(self.chk_bajo)
        for txt, fn, obj in (("Nuevo", self.nuevo, ""), ("Editar", self.editar, "secundario"), ("Entrada/Salida", self.mov, "secundario"), ("CSV", self.csv, "secundario"), ("Eliminar", self.eliminar, "peligro")):
            b = QPushButton(txt); b.clicked.connect(fn)
            if obj: b.setObjectName(obj)
            bar.addWidget(b)
        main.addLayout(bar)
        self.tabla = QTableWidget(0, 7)
        self.tabla.setHorizontalHeaderLabels(["ID", "SKU", "Nombre", "Categoría", "Precio", "Stock", "Mínimo"])
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        main.addWidget(self.tabla)
        self.setCentralWidget(root)

    def _sel_id(self) -> int | None:
        r = self.tabla.currentRow()
        if r < 0:
            QMessageBox.information(self, "Selección", "Selecciona un producto.")
            return None
        return int(self.tabla.item(r, 0).text())

    def refrescar(self) -> None:
        filas = self.db.listar_productos(self.buscar.text(), self.chk_bajo.isChecked())
        self.tabla.setRowCount(len(filas))
        for i, p in enumerate(filas):
            vals = [str(p["id"]), p["sku"], p["nombre"], p["categoria"], f"${p['precio']:,.2f}", str(p["stock"]), str(p["stock_minimo"])]
            bajo = p["stock"] <= p["stock_minimo"]
            for j, v in enumerate(vals):
                it = QTableWidgetItem(v)
                if j in (0, 4, 5, 6): it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if bajo: it.setBackground(QColor("#fee2e2"))
                self.tabla.setItem(i, j, it)
        s = self.db.resumen()
        self.l_tot.setText(str(s["total_productos"])); self.l_bajo.setText(str(s["alertas_stock_bajo"])); self.l_val.setText(f"${s['valor_total']:,.2f}")

    def nuevo(self) -> None:
        d = DialogoProducto(self)
        if d.exec() == QDialog.Accepted:
            try: self.db.agregar_producto(*d.valores()); self.refrescar()
            except ValueError as e: QMessageBox.warning(self, "Validación", str(e))

    def editar(self) -> None:
        pid = self._sel_id()
        if pid is None: return
        data = next((p for p in self.db.listar_productos() if p["id"] == pid), None)
        if not data: return
        d = DialogoProducto(self, data)
        if d.exec() == QDialog.Accepted:
            try: self.db.actualizar_producto(pid, *d.valores()); self.refrescar()
            except ValueError as e: QMessageBox.warning(self, "Validación", str(e))

    def mov(self) -> None:
        pid = self._sel_id()
        if pid is None: return
        d = DialogoMovimiento(self.tabla.item(self.tabla.currentRow(), 2).text(), self)
        if d.exec() == QDialog.Accepted:
            try: self.db.registrar_movimiento(pid, *d.valores()); self.refrescar()
            except ValueError as e: QMessageBox.warning(self, "Validación", str(e))

    def eliminar(self) -> None:
        pid = self._sel_id()
        if pid is not None and QMessageBox.question(self, "Confirmar", "¿Eliminar producto?") == QMessageBox.Yes:
            self.db.eliminar_producto(pid); self.refrescar()

    def csv(self) -> None:
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar CSV", "inventario.csv", "CSV (*.csv)")
        if ruta: QMessageBox.information(self, "Exportado", f"Exportados {self.db.exportar_csv(ruta)} productos.")

    def closeEvent(self, event: Any) -> None:
        self.db.close(); super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv); w = VentanaInventario(); w.show(); sys.exit(app.exec())