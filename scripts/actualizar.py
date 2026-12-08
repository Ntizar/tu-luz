#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
actualizar.py — regenera el snapshot de «Tu luz» desde el visor público de OpenInfraES.

Fuentes (todas públicas, en ntizar.github.io/OpenInfraES/datos/):
  - perfil_municipal.geojson               -> datos/municipios.json  (índice de búsqueda)
  - plantas.geojson                        -> datos/plantas.json     (centrales; REE, licencia restringida)
  - agregado_plantas_ccaa_tecnologia.csv   -> datos/mix_ccaa.json
  - omie_precio.json                       -> datos/omie.json        (precio mayorista, hoy)
  - ree_vivo.json                          -> datos/ree_vivo.json    (foto viva ESIOS/REE)

Si algo falla NO sobrescribe el snapshot anterior: se descarga todo a memoria
y se escribe al final. rc=0 solo si las cinco fuentes se han actualizado.
"""
import csv
import datetime
import io
import json
import pathlib
import sys
import urllib.request

BASE = "https://ntizar.github.io/OpenInfraES/datos/"
RAIZ = pathlib.Path(__file__).resolve().parent.parent
DAT = RAIZ / "datos"

FUENTES = {
    "perfil_municipal.geojson": "INE/IGN vía OpenInfraES",
    "plantas.geojson": "REE (licencia restringida: solo uso interno)",
    "agregado_plantas_ccaa_tecnologia.csv": "OpenInfraES (derivado de REE)",
    "omie_precio.json": "OMIE",
    "ree_vivo.json": "REE/ESIOS (licencia restringida: solo uso interno)",
}


def descargar(nombre, timeout=90):
    req = urllib.request.Request(BASE + nombre, headers={"User-Agent": "tu-luz-mvp/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def guardar(nombre, obj):
    (DAT / nombre).write_text(
        json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )


def main():
    DAT.mkdir(exist_ok=True)
    nuevos = {}

    # 1) municipios: índice ligero de búsqueda
    pm = json.loads(descargar("perfil_municipal.geojson"))
    munis = []
    for f in pm["features"]:
        p = f["properties"]
        c = (f.get("geometry") or {}).get("coordinates") or [None, None]
        munis.append({
            "ine": p.get("cod_ine"),
            "nombre": p.get("municipio"),
            "provincia": p.get("provincia"),
            "ccaa": p.get("ccaa"),
            "poblacion": p.get("poblacion_2023"),
            "lon": round(c[0], 4) if c[0] is not None else None,
            "lat": round(c[1], 4) if c[1] is not None else None,
        })
    nuevos["municipios.json"] = munis

    # 2) centrales: versión.slim (sin geometría completa, coords a 4 decimales ≈ 11 m)
    pl = json.loads(descargar("plantas.geojson"))
    plantas = []
    sin_coord = 0
    for f in pl["features"]:
        p = f["properties"]
        coords = (f.get("geometry") or {}).get("coordinates") or [None, None]
        if coords[0] is None or coords[1] is None:
            sin_coord += 1
            continue
        plantas.append({
            "nombre": p.get("name"),
            "tec": p.get("technology_normalized"),
            "mw": p.get("installed_capacity_mw"),
            "municipio": p.get("municipality"),
            "ine": p.get("cod_ine_municipio"),
            "provincia": p.get("province"),
            "ccaa": p.get("autonomous_region"),
            "lon": round(coords[0], 4),
            "lat": round(coords[1], 4),
        })
    nuevos["plantas.json"] = plantas

    # 3) mix por CCAA y tecnología
    raw = descargar("agregado_plantas_ccaa_tecnologia.csv").decode("utf-8-sig")
    mix = []
    for row in csv.DictReader(io.StringIO(raw)):
        mix.append({
            "ccaa": (row["comunidad"] or "").strip(),
            "tec": (row["tecnologia"] or "").strip(),
            "plantas": int(row["plantas"]),
            "mw": float(row["mw"]),
        })
    nuevos["mix_ccaa.json"] = mix

    # 4) y 5) OMIE y foto viva: copia tal cual
    nuevos["omie.json"] = json.loads(descargar("omie_precio.json"))
    nuevos["ree_vivo.json"] = json.loads(descargar("ree_vivo.json"))

    nuevos["_meta.json"] = {
        "generado": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "fuentes": FUENTES,
        "origen": "https://github.com/Ntizar/OpenInfraES",
        "plantas_sin_coordenadas": sin_coord,
    }

    for nombre, obj in nuevos.items():
        guardar(nombre, obj)

    print(f"OK: {len(munis)} municipios, {len(plantas)} plantas "
          f"({sin_coord} sin coordenadas), {len(mix)} filas CCAA×tecnología")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"FALLO: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)