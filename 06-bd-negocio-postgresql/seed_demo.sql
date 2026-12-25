-- Datos ficticios de ejemplo (no corresponden a personas ni empresas reales)
INSERT INTO categorias (nombre, descripcion) VALUES
    ('Accesorios', 'Accesorios tecnológicos y de uso diario'),
    ('Hogar', 'Artículos prácticos para el hogar'),
    ('Oficina', 'Elementos de escritorio y productividad');

INSERT INTO proveedores (nombre, email, telefono, ciudad) VALUES
    ('Proveedor Demo Andina', 'ventas@andina-demo.example', '+57 000 000 0001', 'Bogotá'),
    ('Distribuidora Demo Sur', 'contacto@sur-demo.example', '+57 000 000 0002', 'Cali');

INSERT INTO productos (sku, nombre, categoria_id, proveedor_id, precio_compra, precio_venta, stock_actual, stock_minimo) VALUES
    ('ACC-001', 'Soporte metálico para portátil', 1, 1, 32000.00, 69000.00, 14, 5),
    ('ACC-002', 'Mouse inalámbrico silencioso', 1, 1, 24000.00, 52000.00, 3, 6),
    ('HOG-001', 'Lámpara LED recargable', 2, 2, 28000.00, 59000.00, 9, 4),
    ('OFI-001', 'Organizador modular de escritorio', 3, 2, 19000.00, 44000.00, 2, 5);

INSERT INTO clientes (nombre_completo, email, telefono, ciudad, direccion) VALUES
    ('Cliente Demo Uno', 'cliente1@example.com', '+57 000 000 0010', 'Pasto', 'Calle Ficticia 10-20'),
    ('Cliente Demo Dos', 'cliente2@example.com', '+57 000 000 0020', 'Medellín', 'Avenida Demo 45-12');

INSERT INTO pedidos (codigo_pedido, cliente_id, estado, subtotal, descuento, total, notas) VALUES
    ('PED-2026-0001', 1, 'entregado', 121000.00, 0.00, 121000.00, 'Pedido de prueba entregado'),
    ('PED-2026-0002', 2, 'pagado', 103000.00, 5000.00, 98000.00, 'Descuento promocional demo');

INSERT INTO detalle_pedidos (pedido_id, producto_id, cantidad, precio_unitario) VALUES
    (1, 1, 1, 69000.00), (1, 2, 1, 52000.00), (2, 3, 1, 59000.00), (2, 4, 1, 44000.00);

INSERT INTO movimientos_inventario (producto_id, tipo, cantidad, motivo, referencia_id) VALUES
    (1, 'entrada', 15, 'Carga inicial demo', NULL),
    (1, 'salida', 1, 'Venta PED-2026-0001', 1),
    (2, 'salida', 1, 'Venta PED-2026-0001', 1),
    (3, 'salida', 1, 'Venta PED-2026-0002', 2),
    (4, 'salida', 1, 'Venta PED-2026-0002', 2);

INSERT INTO pagos (pedido_id, metodo, monto, estado) VALUES
    (1, 'transferencia', 121000.00, 'confirmado'),
    (2, 'tarjeta', 98000.00, 'confirmado');