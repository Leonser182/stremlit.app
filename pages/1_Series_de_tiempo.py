import plotly.express as px
import streamlit as st

from utils import UMBRAL_NORMA, cargar_datos, filtros

st.set_page_config(page_title="Series de tiempo", page_icon="📈", layout="wide")
st.title("📈 Series de tiempo")

dff = filtros(cargar_datos())

col1, col2 = st.columns(2)
freq = col1.radio("Agregación", ["Diaria", "Semanal", "Mensual"], horizontal=True, index=1)
suavizar = col2.checkbox("Mostrar media móvil de 7 días", value=False)

regla = {"Diaria": "D", "Semanal": "W", "Mensual": "MS"}[freq]
serie = (dff.set_index("fecha").groupby("ciudad")["pm25"].resample(regla).mean().reset_index())
if suavizar:
    serie["pm25"] = serie.groupby("ciudad")["pm25"].transform(lambda s: s.rolling(7, min_periods=1).mean() if freq == "Diaria" else s)

fig = px.line(serie, x="fecha", y="pm25", color="ciudad", labels={"pm25": "PM2.5 (µg/m³)", "fecha": ""})
fig.add_hline(y=UMBRAL_NORMA, line_dash="dash", line_color="red", annotation_text="Referencia nacional")
fig.update_xaxes(rangeslider_visible=True)
fig.update_layout(height=520, hovermode="x unified")
st.plotly_chart(fig, width="stretch")

st.caption("Si activas la media móvil con agregación distinta de 'Diaria' no se aplica (ya está suavizada). ¿Cómo lo mejorarías?")
