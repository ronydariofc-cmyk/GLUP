import streamlit as st
import pandas as pd
import os
from datetime import datetime
from zoneinfo import ZoneInfo
from supabase import create_client

st.set_page_config(page_title="GLUP! - Punto de Venta", page_icon="🐒", layout="centered")

st.markdown("""
    <style>
    .block-container {
        padding-top: 3.8rem !important;
        padding-bottom: 5rem !important;
    }
    div[data-testid="stExpander"] details summary p {
        font-size: 18px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def iniciar_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase = iniciar_supabase()

zona_gt = ZoneInfo("America/Guatemala")
ahora = datetime.now(zona_gt)
hoy_str = ahora.strftime("%d/%m/%Y")

if os.path.exists("logo.png"):
    st.image("logo.png", use_container_width=True)

menu = {
    "🥤 Aguas Frescas": {
        "Cremosa": 20.00,
        "Normal": 15.00
    },
    "🍧 Super Granizada (Q20)": {
        "Chicle": 20.00,
        "Fresa-Coco": 20.00,
        "Dálmata": 20.00,
        "Hawaiana-Dulce": 20.00,
        "Piña Colada": 20.00,
        "De Temporada": 20.00
    },
    "🍌 Choco Frutas (Q12)": {
        "Banano": 12.00,
        "Coco": 12.00,
        "Fresa": 12.00,
        "Kiwi": 12.00,
        "Melocotón": 12.00,
        "Melón": 12.00,
        "Papaya": 12.00,
        "Piña": 12.00,
        "Pan": 12.00,
        "Sandía": 12.00
    },
    "🧊 Granizada (Q15)": {
        "Coco": 15.00,
        "Cevichera": 15.00,
        "Fresa": 15.00,
        "Fruta": 15.00,
        "Hawaiana": 15.00,
        "Limón": 15.00,
        "Piña": 15.00,
        "Tamarindo": 15.00
    },
    "🌶️ Tajinazo's (Q12)": {
        "Coco": 12.00,
        "Fresa": 12.00,
        "Piña": 12.00,
        "Pepino": 12.00,
        "Sandía": 12.00
    },
    "🍦 Helados (Q10)": {
        "Oreo": 10.00,
        "Fresa Crema": 10.00,
        "Verduras": 10.00,
        "Mora": 10.00,
        "Manía": 10.00,
        "Cremita": 10.00
    },
    "🍧 Raspados (Q10)": {
        "Chicle": 10.00,
        "Coco": 10.00,
        "Fresa": 10.00,
        "Naranja": 10.00,
        "Piña": 10.00,
        "Tuti-Fruti": 10.00
    },
    "🌮 Snack's": {
        "Chévere": 15.00,
        "Combo Chévere": 25.00,
        "Nachos": 20.00
    }
}

def cargar_ventas():
    respuesta = supabase.table("ventas").select("*").order("id", desc=True).execute()
    return respuesta.data

ventas_nube = cargar_ventas()
df_todas = pd.DataFrame(ventas_nube) if len(ventas_nube) > 0 else pd.DataFrame()

total_hoy = 0.0
if not df_todas.empty and "fecha" in df_todas.columns:
    df_hoy = df_todas[df_todas["fecha"] == hoy_str]
    total_hoy = float(df_hoy["total"].sum())
else:
    df_hoy = pd.DataFrame()

if "carrito" not in st.session_state:
    st.session_state.carrito = []
if "cat_abierta" not in st.session_state:
    st.session_state.cat_abierta = None
if "ver_detalle" not in st.session_state:
    st.session_state.ver_detalle = False
if "vista_actual" not in st.session_state:
    st.session_state.vista_actual = "vender"

nav1, nav2 = st.columns(2)

if nav1.button(
    "🛒 Vender / Menú",
    type="primary" if st.session_state.vista_actual == "vender" else "secondary",
    use_container_width=True
):
    st.session_state.vista_actual = "vender"
    st.rerun()

if nav2.button(
    f"💰 Cuadre Hoy (Q{total_hoy:.0f})",
    type="primary" if st.session_state.vista_actual == "cuadre" else "secondary",
    use_container_width=True
):
    st.session_state.vista_actual = "cuadre"
    st.rerun()

if st.session_state.vista_actual == "vender":
    total_actual = sum(item["Precio"] for item in st.session_state.carrito)
    cant_actual = len(st.session_state.carrito)
    
    st.markdown(
        f"""
        <div style="background-color: #1E3A2F; padding: 10px; border-radius: 10px; text-align: center; border: 2px solid #2ECC71; margin-top: 8px; margin-bottom: 10px;">
            <span style="color: #A3E4D7; font-size: 14px; font-weight: bold;">TOTAL DEL CLIENTE ({cant_actual} artículos)</span><br>
            <span style="color: #FFFFFF; font-size: 40px; font-weight: 900;">Q{total_actual:.2f}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    if cant_actual > 0:
        c1, c2, c3 = st.columns([2, 2, 1])
        
        if c1.button("✅ COBRAR", type="primary", use_container_width=True):
            ahora_cobro = datetime.now(zona_gt)
            hora_exacta = ahora_cobro.strftime("%d/%m/%Y %I:%M:%S %p")
            fecha_corta = ahora_cobro.strftime("%d/%m/%Y")
            
            df_c = pd.DataFrame(st.session_state.carrito)
            res = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
            trabajador_actual = st.session_state.get("nombre_trabajador", "")
            
            filas_guardar = []
            for _, row in res.iterrows():
                filas_guardar.append({
                    "fecha": fecha_corta,
                    "fecha_hora": hora_exacta,
                    "trabajador": trabajador_actual if trabajador_actual else "Sin nombre",
                    "categoria": row["Categoría"],
                    "producto": row["Producto"],
                    "detalle": row["Detalle"],
                    "cantidad": int(row["Cantidad"]),
                    "total": float(row["Precio"] * row["Cantidad"])
                })
            
            supabase.table("ventas").insert(filas_guardar).execute()
            st.session_state.carrito = []
            st.session_state.cat_abierta = None
            st.session_state.ver_detalle = False
            st.toast("¡Venta guardada en la nube!", icon="☁️")
            st.rerun()
            
        texto_editar = "🔼 Cerrar" if st.session_state.ver_detalle else f"📝 Editar ({cant_actual})"
        if c2.button(texto_editar, use_container_width=True):
            st.session_state.ver_detalle = not st.session_state.ver_detalle
            st.rerun()

        if c3.button("🗑️", help="Vaciar todo el pedido", use_container_width=True):
            st.session_state.carrito = []
            st.session_state.ver_detalle = False
            st.rerun()

        if st.session_state.ver_detalle:
            with st.container(border=True):
                st.write("**🧾 Pedido para confirmar con el cliente:**")
                df_c = pd.DataFrame(st.session_state.carrito)
                resumen = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
                
                for idx, row in resumen.iterrows():
                    col_txt, col_menos, col_mas = st.columns([4, 1, 1])
                    subtotal = row["Precio"] * row["Cantidad"]
                    col_txt.write(f"**{row['Cantidad']}x** {row['Detalle']} (Q{subtotal:.0f})")
                    
                    if col_menos.button("➖", key=f"q_menos_{idx}", use_container_width=True):
                        for k, item in enumerate(st.session_state.carrito):
                            if item["Detalle"] == row["Detalle"]:
                                st.session_state.carrito.pop(k)
                                break
                        if len(st.session_state.carrito) == 0:
                            st.session_state.ver_detalle = False
                        st.rerun()
                        
                    if col_mas.button("➕", key=f"q_mas_{idx}", use_container_width=True):
                        st.session_state.carrito.append({
                            "Categoría": row["Categoría"],
                            "Producto": row["Producto"],
                            "Detalle": row["Detalle"],
                            "Precio": row["Precio"]
                        })
                        st.rerun()

    for cat, productos in menu.items():
        en_carrito = sum(1 for item in st.session_state.carrito if item["Categoría"] == cat)
        titulo_expander = f"{cat}  ✅ ({en_carrito})" if en_carrito > 0 else cat
        
        esta_abierto = (st.session_state.cat_abierta == cat)
        with st.expander(titulo_expander, expanded=esta_abierto):
            cols = st.columns(2)
            for i, (prod, precio) in enumerate(productos.items()):
                cant_sabor = sum(1 for item in st.session_state.carrito if item["Detalle"] == f"{cat} - {prod}")
                etiqueta = f"➕ {prod} ({cant_sabor})" if cant_sabor > 0 else f"➕ {prod} (Q{precio:.0f})"
                
                if cols[i % 2].button(etiqueta, key=f"btn_{cat}_{prod}", use_container_width=True):
                    st.session_state.cat_abierta = cat
                    st.session_state.carrito.append({
                        "Categoría": cat,
                        "Producto": prod,
                        "Detalle": f"{cat} - {prod}",
                        "Precio": precio
                    })
                    st.rerun()

    st.text_input("👤 Nombre del colaborador:", key="nombre_trabajador", placeholder="Escribe tu nombre aquí")

elif st.session_state.vista_actual == "cuadre":
    st.subheader(f"💰 Cuadre de Hoy ({hoy_str})")
    st.caption(f"🕒 Hora actual: {ahora.strftime('%I:%M %p')}")
    
    if not df_hoy.empty:
        total_efectivo = df_hoy["total"].sum()
        total_articulos = int(df_hoy["cantidad"].sum())
        
        st.markdown(
            f"""
            <div style="background-color: #1B2631; padding: 15px; border-radius: 10px; text-align: center; border: 2px solid #F1C40F; margin-bottom: 15px;">
                <span style="color: #F9E79F; font-size: 15px; font-weight: bold;">EFECTIVO A ENTREGAR HOY</span><br>
                <span style="color: #FFFFFF; font-size: 42px; font-weight: 900;">Q{total_efectivo:.2f}</span><br>
                <span style="color: #D5DBDB; font-size: 14px;">{total_articulos} productos vendidos hoy</span>
            </div>
