# Diseño de Base de Datos Comercial e Inventario (PostgreSQL)

> **Proyecto piloto demostrativo** creado con asistencia de IA como prototipo funcional listo para adaptar a un negocio real. Todos los datos de `seed_demo.sql` son ficticios.

## Qué incluye
- `schema.sql`: modelo relacional normalizado con PK/FK, `CHECK`, columna generada `subtotal`, índices, trigger `updated_at` y vista `vista_stock_bajo`.
- `seed_demo.sql`: carga de prueba con datos ficticios (`example.com`).
- `queries_reportes.sql`: 6 reportes frecuentes (reposición, ventas por mes, top productos, clientes, movimientos y pagos).

## Modelo entidad-relación

```mermaid
erDiagram
  CATEGORIAS ||--o{ PRODUCTOS : agrupa
  PROVEEDORES ||--o{ PRODUCTOS : suministra
  CLIENTES ||--o{ PEDIDOS : realiza
  PEDIDOS ||--|{ DETALLE_PEDIDOS : contiene
  PRODUCTOS ||--o{ DETALLE_PEDIDOS : incluido_en
  PRODUCTOS ||--o{ MOVIMIENTOS_INVENTARIO : registra
  PEDIDOS ||--o{ PAGOS : liquida
```

## Ejecución en PostgreSQL
```bash
createdb tienda_demo
psql -d tienda_demo -f schema.sql
psql -d tienda_demo -f seed_demo.sql
psql -d tienda_demo -f queries_reportes.sql
```