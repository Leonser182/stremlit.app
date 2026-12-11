import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Integración con Power BI", page_icon="🔗", layout="wide")
st.title("🔗 Integración con Power BI")

st.markdown("""
Esta página **incrusta tu tablero de Power BI dentro de la app de Streamlit**.

**Pasos**
1. En Power BI Desktop, publica tu informe en el Servicio de Power BI.
2. En el Servicio: **Archivo → Insertar informe → Publicar en la web (pública)**.
3. Copia la **URL del vínculo** (no el código HTML) y pégala abajo.

> ⚠️ *Publicar en la web* hace el informe **público**. Úsalo solo con datos abiertos o sintéticos, como los de esta práctica.
> Tu organización puede tener esta opción deshabilitada; en ese caso usa capturas o el modo de presentación.
""")

url = st.text_input("URL de 'Publicar en la web'", placeholder="https://app.powerbi.com/view?r=...")
alto = st.slider("Alto del visor (px)", 400, 900, 620, 20)

if url.startswith("https://app.powerbi.com/"):
    components.iframe(url, height=alto, scrolling=False)
elif url:
    st.error("La URL debe empezar por https://app.powerbi.com/")
else:
    st.info("Pega la URL para ver tu tablero aquí.")

st.divider()
st.markdown("""
**Para discutir en clase**
- ¿Qué aporta cada pieza? Power BI: modelo y distribución a usuarios de negocio. Streamlit: lógica personalizada y analítica en Python.
- ¿Qué pasa si los datos cambian? El iframe muestra lo que Power BI tenga publicado; Streamlit lee su propio archivo.
- ¿Qué alternativas hay para datos privados? Power BI Embedded o el visor con autenticación de la organización (requieren licencias y configuración de TI).
""")
