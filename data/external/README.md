# Datos externos

`obm_capa3/` contiene una copia de las 23 series diarias de la auditoría
Open Bitcoin Metrics (OBM) generadas por `<obm>` en el commit
`3efb1e0`.

- Fuente: `<obm>/capa3`
- Cobertura: 2009-01-03 a 2026-10-08
- Formato: CSV diario, esquema OBM
- Uso actual: ninguno; el laboratorio es precio/TA
- Uso previsto: features on-chain para una fase posterior
- Integridad: `SHA256SUMS` cubre la copia local
- `MANIFEST.sha256` y `VALIDATION.md` se conservan como procedencia de la auditoría

Para refrescar la copia después de actualizar `obm`:

```bash
cp <obm>/capa3/*.csv /opt/quant/data/external/obm_capa3/
cd /opt/quant/data/external/obm_capa3
sha256sum *.csv VALIDATION.md > SHA256SUMS
sha256sum -c SHA256SUMS
```
