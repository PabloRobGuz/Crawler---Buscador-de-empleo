import streamlit as st
import requests
import pandas as pd

# --- CONFIGURACIÓN DE LA PAGINA WEB ---
st.set_page_config(page_title="Buscador de Empleos IT", page_icon="💼", layout="wide")

# --- CONFIGURACION DE FILTROS ---
PALABRAS_POSITIVAS = [
    "junior", "jr", "trainee", "becario", "intern", "practicante", 
    "soporte", "helpdesk", "desarrollo web", "frontend", "backend", 
    "full stack", "it", "sistemas", "desarrollador"
]
PALABRAS_NEGATIVAS = [
    "senior", "sr.", "lead", "principal", "gerente", 
    "manager", "director", "arquitecto", "vp", "head"
]

def filtrar_oferta(titulo):
    titulo_lower = titulo.lower()
    if any(neg in titulo_lower for neg in PALABRAS_NEGATIVAS):
        return False
    if any(pos in titulo_lower for pos in PALABRAS_POSITIVAS):
        return True
    return False

# --- FUNCIONES DE BUSQUEDA (BACKEND) ---
@st.cache_data(show_spinner=False)
def buscar_en_talentosy():
    base = "https://talentosy.com/api/v1"
    familias_interes = ['desarrollador', 'soporte-ti']
    resultados = []
    for familia in familias_interes:
        for modalidad in ['all', 'remoto', 'hibrido', 'presencial']:
            url = f"{base}/jobs/search/guadalajara/{familia}/{modalidad}.json"
            try:
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    for job in resp.json().get('jobs', []):
                        resultados.append({
                            'titulo': job.get('title', ''), 'empresa': job.get('company', ''),
                            'ubicacion': job.get('city', 'Guadalajara'),
                            'enlace': f"https://talentosy.com/jobs/{job.get('id')}/", 'fuente': 'Talentosy'
                        })
            except: continue
    return resultados

@st.cache_data(show_spinner=False)
def buscar_en_vacantes_digitales():
    resultados = []
    for termino in ["desarrollador", "soporte"]:
        url = f"https://vacantesdigitales.com/api/search?q={termino}"
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                lista_ofertas = data if isinstance(data, list) else data.get('jobs', [])
                for job in lista_ofertas:
                    resultados.append({
                        'titulo': job.get('title', ''), 'empresa': job.get('company', ''),
                        'ubicacion': job.get('location', 'México'),
                        'enlace': job.get('url', ''), 'fuente': 'Vacantes Digitales'
                    })
        except: pass
    return resultados

@st.cache_data(show_spinner=False)
def buscar_en_himalayas():
    resultados = []
    url = "https://himalayas.app/jobs/api/search?country=mexico&limit=50"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            for job in resp.json().get('jobs', []):
                resultados.append({
                    'titulo': job.get('title', ''), 'empresa': job.get('companyName', ''),
                    'ubicacion': 'Remoto (México)', 'enlace': job.get('applicationLink', ''), 'fuente': 'Himalayas'
                })
    except: pass
    return resultados

# --- INTERFAZ GRAFICA (FRONTEND) ---
st.title("Buscador de Empleos - Guadalajara")
st.markdown("""
Esta aplicación busca ofertas de **Desarrollo Web** y **Soporte TI** para niveles **Junior, Trainee o Becario**.
Consulta múltiples fuentes en tiempo real.
""")

# Boton para iniciar la busqueda
if st.button("Iniciar Busqueda de Empleos", type="primary"):
    
    with st.spinner("Buscando en multiples fuentes... Esto puede tomar unos segundos."):
        t_ofertas = buscar_en_talentosy()
        v_ofertas = buscar_en_vacantes_digitales()
        h_ofertas = buscar_en_himalayas()
        
        todas = t_ofertas + v_ofertas + h_ofertas
        filtradas = [of for of in todas if filtrar_oferta(of['titulo'])]
        unicas = list({(o['titulo'].lower(), o['empresa'].lower()): o for o in filtradas}.values())
        
        if unicas:
            st.success(f"Se han encontrado {len(unicas)} ofertas que coinciden con tu perfil")
            
            df = pd.DataFrame(unicas)
            df = df[['titulo', 'empresa', 'ubicacion', 'fuente', 'enlace']]
            df.columns = ['Puesto', 'Empresa', 'Ubicación', 'Fuente', 'Enlace para Aplicar']
            
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Enlace para Aplicar": st.column_config.LinkColumn(
                        "Aplicar",
                        display_text="Ir a la oferta 🔗"
                    )
                }
            )
        else:
            st.warning("No se encontraron ofertas nuevas en este momento. Intenta de nuevo más tarde.")