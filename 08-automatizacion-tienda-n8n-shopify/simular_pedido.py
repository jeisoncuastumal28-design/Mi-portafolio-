"""Validador y simulador en Python del flujo Shopify -> n8n (proyecto piloto)."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

UMBRAL_REVISION = 300_000.0

def procesar_pedido(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("El payload debe ser un objeto JSON.")
    order_number = payload.get("order_number")
    customer = payload.get("customer") or {}
    email = str(customer.get("email", "")).strip()
    if not order_number:
        raise ValueError("Falta order_number.")
    if not email or "@" not in email:
        raise ValueError("El correo del cliente es inválido o falta.")
    items_raw = payload.get("line_items") or []
    if not items_raw:
        raise ValueError("El pedido no contiene productos.")
    items, total_calc = [], 0.0
    for item in items_raw:
        qty, price = int(item.get("quantity", 0)), float(item.get("price", 0))
        if qty <= 0 or price < 0:
            raise ValueError(f"Cantidad o precio inválido para SKU {item.get('sku')}.")
        total_calc += qty * price
        items.append({"sku": str(item.get("sku", "SIN-SKU")).strip().upper(), "title": str(item.get("title", "")).strip(), "quantity": qty, "price": round(price, 2)})
    total = round(float(payload.get("total_price", total_calc)), 2)
    moneda = str(payload.get("currency", "COP")).upper()
    nombre = f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip() or "cliente"
    return {
        "codigo_pedido": f"SHOP-{order_number}",
        "cliente": nombre,
        "email": email,
        "ciudad": str((payload.get("shipping_address") or {}).get("city", "")).strip(),
        "moneda": moneda,
        "total": total,
        "total_calculado": round(total_calc, 2),
        "unidades_totales": sum(i["quantity"] for i in items),
        "requiere_revision_manual": total >= UMBRAL_REVISION,
        "items": items,
        "borrador_confirmacion": f"Hola {nombre}, recibimos tu pedido SHOP-{order_number} por {total:,.2f} {moneda}. Nuestro equipo confirmará el despacho pronto.",
    }

if __name__ == "__main__":
    p = json.loads(Path(__file__).with_name("ejemplo_pedido.json").read_text(encoding="utf-8"))
    print(json.dumps(procesar_pedido(p), ensure_ascii=False, indent=2))