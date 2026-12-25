# Automatización de Pedidos Shopify + n8n

> **Proyecto piloto demostrativo** creado con asistencia de IA como prototipo importable en n8n. No incluye credenciales ni envía correos automáticamente.

## Flujo
```mermaid
flowchart LR
  W["Webhook Pedido Shopify"] --> V["Normalizar y Validar"]
  V --> I{"Monto >= 300.000 COP?"}
  I -->|"Sí"| R["Revisión manual"]
  I -->|"No"| B["Borrador de confirmación"]
  R --> O["Responder JSON"]
  B --> O
```

## Pruebas locales
```bash
python simular_pedido.py
python -m unittest test_simulador.py -v
```