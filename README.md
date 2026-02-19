# Software de pedidos de compra (Argentina)

Este proyecto permite cargar y listar pedidos de compra con datos básicos solicitados habitualmente en Argentina:

- Número de pedido
- Fecha
- Razón social y CUIT del comprador
- Razón social y CUIT del proveedor
- Condición frente al IVA
- Moneda
- Subtotal, IVA y total
- Observaciones

## Uso rápido

```bash
python3 src/pedidos_compra.py crear \
  --numero-pedido OC-0001 \
  --fecha 2026-02-19 \
  --razon-social-comprador "Empresa Compradora SA" \
  --cuit-comprador 30-71677889-0 \
  --razon-social-proveedor "Proveedor SRL" \
  --cuit-proveedor 30-70721600-6 \
  --condicion-iva "Responsable Inscripto" \
  --subtotal 100000 \
  --iva 21000 \
  --total 121000
```

Para listar:

```bash
python3 src/pedidos_compra.py listar
```

## Validaciones incluidas

- Formato de fecha ISO `AAAA-MM-DD`.
- CUIT argentino con validación de dígito verificador.
- El total debe coincidir con `subtotal + iva`.
- Importes no negativos.

La información se guarda en SQLite (`pedidos_compra.db`) en la raíz del proyecto.
