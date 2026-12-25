-- 1. Alertas de stock bajo
SELECT * FROM vista_stock_bajo;

-- 2. Ventas por mes (excluyendo cancelados)
SELECT DATE_TRUNC('month', creado_en)::DATE AS mes, COUNT(*) AS total_pedidos, SUM(total) AS ingresos_netos
FROM pedidos WHERE estado <> 'cancelado' GROUP BY 1 ORDER BY 1 DESC;

-- 3. Top productos vendidos
SELECT pr.sku, pr.nombre, SUM(dp.cantidad) AS unidades_vendidas, SUM(dp.subtotal) AS facturacion
FROM detalle_pedidos dp
JOIN pedidos pe ON pe.id = dp.pedido_id AND pe.estado <> 'cancelado'
JOIN productos pr ON pr.id = dp.producto_id
GROUP BY pr.sku, pr.nombre ORDER BY unidades_vendidas DESC, facturacion DESC;

-- 4. Clientes con mayor compra
SELECT c.nombre_completo, c.ciudad, COUNT(p.id) AS pedidos, COALESCE(SUM(p.total), 0) AS total_gastado
FROM clientes c LEFT JOIN pedidos p ON p.cliente_id = c.id AND p.estado <> 'cancelado'
GROUP BY c.id, c.nombre_completo, c.ciudad ORDER BY total_gastado DESC;

-- 5. Últimos movimientos de inventario
SELECT m.creado_en, p.sku, p.nombre, m.tipo, m.cantidad, m.motivo
FROM movimientos_inventario m JOIN productos p ON p.id = m.producto_id
ORDER BY m.creado_en DESC LIMIT 50;

-- 6. Pagos confirmados por método
SELECT metodo, COUNT(*) AS transacciones, SUM(monto) AS total_recibido
FROM pagos WHERE estado = 'confirmado' GROUP BY metodo ORDER BY total_recibido DESC;