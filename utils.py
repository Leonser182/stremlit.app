"""Funciones compartidas por todas las páginas de la app."""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

UMBRAL_OMS = 15
UMBRAL_NORMA = 37

RUTAS = [
    "calidad_aire_limpio.parquet", "calidad_aire_limpio.csv",
    "datos/calidad_aire_limpio.parquet", "datos/calidad_aire_limpio.csv",
    "../datos/calidad_aire_limpio.parquet", "../datos/calidad_aire_limpio.csv",
    "salida/calidad_aire_limpio.parquet", "salida/calidad_aire_limpio.csv",
]
BASE = Path(__file__).parent


@st.cache_data(show_spinner="Cargando datos...")
def _leer(ruta: str) -> pd.DataFrame:
    df = pd.read_parquet(ruta) if ruta.endswith(".parquet") else pd.read_csv(ruta)
    df["fecha"] = pd.to_datetime(df["fecha"])
    return df


def cargar_datos() -> pd.DataFrame:
    """Busca el dataset limpio; si no está, pide subirlo."""
    for r in RUTAS:
        for base in (Path.cwd(), BASE):
            p = (base / r)
            if p.exists():
                df = _leer(str(p))
                return _derivadas(df)
    st.warning("No encuentro `calidad_aire_limpio.csv`. Súbelo aquí (sale del cuaderno de la clase 2).")
    archivo = st.file_uploader("Sube calidad_aire_limpio.csv", type="csv")
    if archivo is None:
        st.stop()
    df = pd.read_csv(archivo)
    df["fecha"] = pd.to_datetime(df["fecha"])
    return _derivadas(df)


def _derivadas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "anio_mes" not in df:
        df["anio_mes"] = df["fecha"].dt.to_period("M").astype(str)
    return df


def filtros(df: pd.DataFrame) -> pd.DataFrame:
    """Filtros de la barra lateral. Devuelve el DataFrame filtrado."""
    st.sidebar.header("Filtros")
    ciudades = sorted(df["ciudad"].unique())
    sel = st.sidebar.multiselect("Ciudades", ciudades, default=ciudades)
    f_min, f_max = df["fecha"].min().date(), df["fecha"].max().date()
    rango = st.sidebar.date_input("Rango de fechas", (f_min, f_max), min_value=f_min, max_value=f_max)
    if isinstance(rango, tuple) and len(rango) == 2:
        ini, fin = rango
    else:
        ini, fin = f_min, f_max
    out = df[df["ciudad"].isin(sel) & df["fecha"].between(pd.Timestamp(ini), pd.Timestamp(fin))]
    if out.empty:
        st.warning("Los filtros no dejan ningún dato. Amplía la selección.")
        st.stop()
    return out
