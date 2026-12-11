import plotly.express as px
import streamlit as st

from utils import UMBRAL_NORMA, cargar_datos, filtros

st.set_page_config(page_title="Mapa y estaciones", page_icon="🗺️", layout="wide")
st.title("🗺️ Mapa y estaciones")

dff = filtros(cargar_datos())

est = (dff.groupby(["departamento", "ciudad", "estacion", "latitud", "longitud"], as_index=False)
          .agg(pm25=("pm25", "mean"), dias_alerta=("pm25", lambda s: int((s > UMBRAL_NORMA).sum()))))
est["pm25"] = est["pm25"].round(1)

tab_mapa, tab_tree, tab_tabla = st.tabs(["Mapa", "Treemap", "Tabla"])

with tab_mapa:
    fig = px.scatter_geo(est, lat="latitud", lon="longitud", size="pm25", color="pm25",
                         hover_name="estacion", hover_data={"ciudad": True, "dias_alerta": True, "latitud": False, "longitud": False},
                         color_continuous_scale="RdYlGn_r", size_max=24)
    fig.update_geos(fitbounds="locations", showcountries=True, showland=True, landcolor="#f1f5f9")
    fig.update_layout(height=580)
    st.plotly_chart(fig, width="stretch")

with tab_tree:
    fig = px.treemap(est, path=[px.Constant("Colombia"), "departamento", "ciudad", "estacion"],
                     values="pm25", color="pm25", color_continuous_scale="RdYlGn_r")
    fig.update_layout(height=560)
    st.plotly_chart(fig, width="stretch")

with tab_tabla:
    st.dataframe(est.sort_values("pm25", ascending=False), width="stretch", hide_index=True)
