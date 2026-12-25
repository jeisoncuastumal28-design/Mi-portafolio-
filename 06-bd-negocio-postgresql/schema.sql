-- Proyecto piloto: Esquema PostgreSQL para gestión de tienda comercial e inventario
-- Nota: Prototipo demostrativo listo para adaptar a un negocio real.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE categorias (
    id              SERIAL PRIMARY KEY,
    nombre          VARCHAR(80) NOT NULL UNIQUE,
    descripcion     TEXT,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE proveedores (
    id              SERIAL PRIMARY KEY,
    nombre          VARCHAR(120) NOT NULL,
    email           VARCHAR(150) UNIQUE,
    telefono        VARCHAR(30),
    ciudad          VARCHAR(80),
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE productos (
    id              SERIAL PRIMARY KEY,
    sku             VARCHAR(40) NOT NULL UNIQUE,
    nombre          VARCHAR(140) NOT NULL,
    categoria_id    INT NOT NULL REFERENCES categorias(id) ON DELETE RESTRICT,
    proveedor_id    INT REFERENCES proveedores(id) ON DELETE SET NULL,
    precio_compra   NUMERIC(12, 2) NOT NULL CHECK (precio_compra >= 0),
    precio_venta    NUMERIC(12, 2) NOT NULL CHECK (precio_venta >= 0),
    stock_actual    INT NOT NULL DEFAULT 0 CHECK (stock_actual >= 0),
    stock_minimo    INT NOT NULL DEFAULT 5 CHECK (stock_minimo >= 0),
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    actualizado_en  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE clientes (
    id              SERIAL PRIMARY KEY,
    nombre_completo VARCHAR(140) NOT NULL,
    email           VARCHAR(150) UNIQUE,
    telefono        VARCHAR(30),
    ciudad          VARCHAR(80),
    direccion       TEXT,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE pedidos (
    id              SERIAL PRIMARY KEY,
    codigo_pedido   VARCHAR(40) NOT NULL UNIQUE,
    cliente_id      INT NOT NULL REFERENCES clientes(id) ON DELETE RESTRICT,
    estado          VARCHAR(20) NOT NULL DEFAULT 'pendiente'
                    CHECK (estado IN ('pendiente', 'pagado', 'en_camino', 'entregado', 'cancelado')),
    subtotal        NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK (subtotal >= 0),
    descuento       NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK (descuento >= 0),
    total           NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK (total >= 0),
    notas           TEXT,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    actualizado_en  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_total_coherente CHECK (total = GREATEST(subtotal - descuento, 0))
);

CREATE TABLE detalle_pedidos (
    id              SERIAL PRIMARY KEY,
    pedido_id       INT NOT NULL REFERENCES pedidos(id) ON DELETE CASCADE,
    producto_id     INT NOT NULL REFERENCES productos(id) ON DELETE RESTRICT,
    cantidad        INT NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(12, 2) NOT NULL CHECK (precio_unitario >= 0),
    subtotal        NUMERIC(12, 2) GENERATED ALWAYS AS (cantidad * precio_unitario) STORED,
    UNIQUE (pedido_id, producto_id)
);

CREATE TABLE movimientos_inventario (
    id              SERIAL PRIMARY KEY,
    producto_id     INT NOT NULL REFERENCES productos(id) ON DELETE RESTRICT,
    tipo            VARCHAR(20) NOT NULL CHECK (tipo IN ('entrada', 'salida', 'ajuste')),
    cantidad        INT NOT NULL CHECK (cantidad > 0),
    motivo          VARCHAR(200) NOT NULL,
    referencia_id   INT,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE pagos (
    id              SERIAL PRIMARY KEY,
    pedido_id       INT NOT NULL REFERENCES pedidos(id) ON DELETE RESTRICT,
    metodo          VARCHAR(30) NOT NULL CHECK (metodo IN ('transferencia', 'tarjeta', 'efectivo', 'contraentrega')),
    monto           NUMERIC(12, 2) NOT NULL CHECK (monto > 0),
    estado          VARCHAR(20) NOT NULL DEFAULT 'confirmado'
                    CHECK (estado IN ('pendiente', 'confirmado', 'reembolsado')),
    pagado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_productos_categoria ON productos(categoria_id);
CREATE INDEX idx_productos_stock ON productos(stock_actual, stock_minimo);
CREATE INDEX idx_pedidos_cliente ON pedidos(cliente_id);
CREATE INDEX idx_pedidos_estado_fecha ON pedidos(estado, creado_en DESC);
CREATE INDEX idx_detalle_pedido ON detalle_pedidos(pedido_id);
CREATE INDEX idx_movimientos_producto ON movimientos_inventario(producto_id, creado_en DESC);

CREATE OR REPLACE FUNCTION actualizar_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.actualizado_en = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_productos_actualizado
BEFORE UPDATE ON productos
FOR EACH ROW EXECUTE FUNCTION actualizar_timestamp();

CREATE TRIGGER trg_pedidos_actualizado
BEFORE UPDATE ON pedidos
FOR EACH ROW EXECUTE FUNCTION actualizar_timestamp();

CREATE OR REPLACE VIEW vista_stock_bajo AS
SELECT p.id, p.sku, p.nombre, c.nombre AS categoria, pr.nombre AS proveedor,
       p.stock_actual, p.stock_minimo, (p.stock_minimo - p.stock_actual) AS unidades_faltantes
FROM productos p
JOIN categorias c ON c.id = p.categoria_id
LEFT JOIN proveedores pr ON pr.id = p.proveedor_id
WHERE p.activo = TRUE AND p.stock_actual <= p.stock_minimo
ORDER BY unidades_faltantes DESC, p.nombre ASC;