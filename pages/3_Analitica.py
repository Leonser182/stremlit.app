import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from utils import UMBRAL_NORMA, cargar_datos, filtros

st.set_page_config(page_title="Analítica", page_icon="🔬", layout="wide")
st.title("🔬 Analítica con Python")
st.caption("Lo que Python calcula y Power BI no hace fácil: episodios, distribuciones y segmentación.")

dff = filtros(cargar_datos())
tab_ep, tab_dist, tab_cl = st.tabs(["Episodios", "Distribución", "Segmentación (KMeans)"])

# ------------------------------------------------------------------ episodios
with tab_ep:
    ciudad = st.selectbox("Ciudad", sorted(dff["ciudad"].unique()))
    umbral = st.slider("Umbral de episodio (× mediana de la ciudad)", 1.2, 2.5, 1.8, 0.1)
    d = dff[dff["ciudad"] == ciudad].groupby("fecha", as_index=False)["pm25"].mean().sort_values("fecha")
    d["ma7"] = d["pm25"].rolling(7, min_periods=4).mean()
    d["episodio"] = d["ma7"] > umbral * d["pm25"].median()
    st.metric("Días en episodio", int(d["episodio"].sum()))
    fig = go.Figure()
    fig.add_scatter(x=d["fecha"], y=d["pm25"], mode="lines", name="Diario", line=dict(color="#cbd5e1"))
    fig.add_scatter(x=d["fecha"], y=d["ma7"], mode="lines", name="Media móvil 7 d", line=dict(color="#2563eb"))
    ep = d[d["episodio"]]
    fig.add_scatter(x=ep["fecha"], y=ep["ma7"], mode="markers", name="Episodio", marker=dict(color="red", size=6))
    fig.update_layout(height=450, yaxis_title="PM2.5 (µg/m³)")
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ distribución
with tab_dist:
    var = st.selectbox("Variable", ["pm25", "pm10", "temperatura", "humedad"])
    tipo = st.radio("Gráfico", ["Boxplot", "Violín", "Histograma"], horizontal=True)
    if tipo == "Boxplot":
        fig = px.box(dff, x="ciudad", y=var, color="ciudad")
    elif tipo == "Violín":
        fig = px.violin(dff, x="ciudad", y=var, color="ciudad", box=True)
    else:
        fig = px.histogram(dff, x=var, color="ciudad", nbins=50, barmode="overlay", opacity=0.6)
    fig.update_layout(height=480, showlegend=False if tipo != "Histograma" else True)
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ clusters
with tab_cl:
    k = st.slider("Número de grupos (k)", 2, 5, 3)
    perfil = (dff.groupby(["ciudad", "estacion"])
                 .agg(pm25_prom=("pm25", "mean"), pm25_std=("pm25", "std"), pm10_prom=("pm10", "mean"),
                      temp_prom=("temperatura", "mean"), hum_prom=("humedad", "mean"),
                      pct_alerta=("pm25", lambda s: (s > UMBRAL_NORMA).mean() * 100))
                 .reset_index().dropna())
    if len(perfil) < k:
        st.warning("Hay menos estaciones que grupos. Selecciona más ciudades o baja k.")
    else:
        X = StandardScaler().fit_transform(perfil.drop(columns=["ciudad", "estacion"]))
        perfil["grupo"] = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(X).astype(str)
        fig = px.scatter(perfil, x="pm25_prom", y="pct_alerta", color="grupo", symbol="ciudad",
                         hover_name="estacion", size="pm10_prom",
                         labels={"pm25_prom": "PM2.5 promedio", "pct_alerta": "% días en alerta"})
        fig.update_layout(height=520)
        st.plotly_chart(fig, width="stretch")
        st.dataframe(perfil.round(1).sort_values("pm25_prom"), width="stretch", hide_index=True)
