"""Página principal · Observatorio de calidad del aire (clase 4)."""
import plotly.express as px
import streamlit as st

from utils import UMBRAL_NORMA, UMBRAL_OMS, cargar_datos, filtros

st.set_page_config(page_title="Observatorio de calidad del aire", page_icon="🌫️", layout="wide")

df = cargar_datos()
dff = filtros(df)

st.title("🌫️ Observatorio de calidad del aire")
st.caption("Colombia · 2024-2025 · Datos sintéticos para práctica de visualización")

# ---- KPIs ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("PM2.5 promedio", f"{dff['pm25'].mean():.1f} µg/m³")
dias_alerta = int((dff.groupby(["ciudad", "fecha"])["pm25"].mean() > UMBRAL_NORMA).sum())
c2.metric("Días ciudad en alerta", f"{dias_alerta:,}", help=f"PM2.5 diario > {UMBRAL_NORMA} µg/m³")
peor = dff.groupby("ciudad")["pm25"].mean().idxmax()
c3.metric("Ciudad con mayor PM2.5", peor)
pct_ok = (dff["pm25"] <= UMBRAL_OMS).mean() * 100
c4.metric("% mediciones bajo guía OMS", f"{pct_ok:.0f} %")

# ---- Gráfico principal ----
st.subheader("PM2.5 promedio por ciudad")
prom = dff.groupby("ciudad", as_index=False)["pm25"].mean().sort_values("pm25")
fig = px.bar(prom, x="pm25", y="ciudad", orientation="h", color="pm25",
             color_continuous_scale="RdYlGn_r", labels={"pm25": "PM2.5 (µg/m³)", "ciudad": ""})
fig.add_vline(x=UMBRAL_OMS, line_dash="dash", line_color="green", annotation_text="OMS")
fig.add_vline(x=UMBRAL_NORMA, line_dash="dash", line_color="red", annotation_text="Norma")
fig.update_layout(height=420, coloraxis_showscale=False)
st.plotly_chart(fig, width="stretch")

with st.expander("Ver los datos filtrados"):
    st.dataframe(dff.head(500), width="stretch")
    st.download_button("Descargar CSV filtrado", dff.to_csv(index=False).encode("utf-8-sig"),
                       "calidad_aire_filtrado.csv", "text/csv")

st.info("Usa el menú de la izquierda para navegar: series de tiempo, mapa, analítica e integración con Power BI.")
