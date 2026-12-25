# Aplicación de Inventario de Escritorio (Python + PySide6 + SQLite)

> **Proyecto piloto demostrativo** creado con asistencia de IA como prototipo funcional. La capa de datos (`db.py`) está verificada con pruebas unitarias en `test_db.py`.

## Funcionalidades
- CRUD completo de productos con validación de SKU único y valores no negativos.
- Entradas y salidas de stock evitando inventario negativo.
- Indicadores de total de productos, alertas de stock bajo y valor total en inventario.
- Búsqueda por SKU/nombre/categoría, filtro de stock bajo y exportación a CSV.

## Ejecución local
```bash
pip install -r requirements.txt
python app.py
```

## Pruebas unitarias (sin GUI)
```bash
python -m unittest test_db.py -v
```