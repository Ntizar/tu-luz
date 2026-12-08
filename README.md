# Tu luz — MVP interno

«¿De dónde viene tu luz?» — versión española del proyecto Headwatts
(`headwatts.rmcentush.com`, [tuit de origen](https://x.com/rmcentush/status/2129980340613886212)),
hecha con los datos del visor [OpenInfraES](https://github.com/Ntizar/OpenInfraES).

Eliges un municipio y ves:

1. las centrales de tu municipio (o de tu provincia, si no hay en el municipio),
2. el mix de potencia instalada de tu CCAA,
3. el precio mayorista OMIE de hoy (a cuarto de hora),
4. la foto viva del sistema eléctrico español (ESIOS/REE).

## Lo que NO es

- **No traza centrales → municipio.** La red es una malla y el dato público no dice
  qué planta alimenta tu calle; las centrales se muestran por proximidad administrativa.
- El precio OMIE es **solo mayorista**: no incluye peajes, impuestos ni margen
  del comercializador.

## Datos (snapshot en `datos/`)

| fichero | fuente | licencia |
|---|---|---|
| `municipios.json` | INE/IGN vía OpenInfraES | abierta |
| `plantas.json` | REE | **restringida — solo uso interno** |
| `mix_ccaa.json` | OpenInfraES (derivado de REE) | restringida |
| `omie.json` | OMIE | abierta con atribución |
| `ree_vivo.json` | REE/ESIOS | restringida |

⚠️ **No publicar sin resolver la licencia de REE** (su aviso legal prohíbe la
reutilización; la capa `plantas` del visor ya va marcada «restringida»). Alternativa
si se publica: rehacer el inventario de centrales con OSM (`power=plant`, ODbL).

## Actualizar

```bash
python3 scripts/actualizar.py
```

Descarga las cinco fuentes del visor público de OpenInfraES y regenera el snapshot.
Si alguna fuente falla, se conserva el snapshot anterior y el script sale en rojo.

## Origen

Inspirado en Headwatts (Ryan McEntush). Datos e infraestructura: OpenInfraES (David Antizar).
Repo privado: MVP de validación, no destinado a público.