import streamlit as st
import pandas as pd
import os
from datetime import datetime
from zoneinfo import ZoneInfo
from supabase import create_client

st.set_page_config(page_title="GLUP! - Punto de Venta", page_icon="🐒", layout="centered")
st.markdown("<style>.block-container { padding-top: 3.8rem !important; padding-bottom: 5rem !important; } div[data-testid='stExpander'] details summary p { font-size: 18px; font-weight: bold; }</style>", unsafe_allow_html=True)

@st.cache_resource
def iniciar_supabase():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

supabase = iniciar_supabase()
zona_gt = ZoneInfo("America/Guatemala")
ahora = datetime.now(zona_gt)
hoy_str = ahora.strftime("%d/%m/%Y")

if os.path.exists("logo.png"):
    st.image("logo.png", use_container_width=True)

menu = {
    "🥤 Aguas Frescas": {"Cremosa": 20.0, "Normal": 15.0},
    "🍧 Super Granizada (Q20)": {"Chicle": 20.0, "Fresa-Coco": 20.0, "Dálmata": 20.0, "Hawaiana-Dulce": 20.0, "Piña Colada": 20.0, "De Temporada": 20.0},
    "🍌 Choco Frutas (Q12)": {"Banano": 12.0, "Coco": 12.0, "Fresa": 12.0, "Kiwi": 12.0, "Melocotón": 12.0, "Melón": 12.0, "Papaya": 12.0, "Piña": 12.0, "Pan": 12.0, "Sandía": 12.0},
    "🧊 Granizada (Q15)": {"Coco": 15.0, "Cevichera": 15.0, "Fresa": 15.0, "Fruta": 15.0, "Hawaiana": 15.0, "Limón": 15.0, "Piña": 15.0, "Tamarindo": 15.0},
    "🌶️ Tajinazo's (Q12)": {"Coco": 12.0, "Fresa": 12.0, "Piña": 12.0, "Pepino": 12.0, "Sandía": 12.0},
    "🍦 Helados (Q10)": {"Oreo": 10.0, "Fresa Crema": 10.0, "Verduras": 10.0, "Mora": 10.0, "Manía": 10.0, "Cremita": 10.0},
    "🍧 Raspados (Q10)": {"Chicle": 10.0, "Coco": 10.0, "Fresa": 10.0, "Naranja": 10.0, "Piña": 10.0, "Tuti-Fruti": 10.0},
    "🌮 Snack's": {"Chévere": 15.0, "Combo Chévere": 25.0, "Nachos": 20.0}
}

ventas_nube = supabase.table("ventas").select("*").order("id", desc=True).execute().data
df_todas = pd.DataFrame(ventas_nube) if len(ventas_nube) > 0 else pd.DataFrame()
df_hoy = df_todas[df_todas["fecha"] == hoy_str] if (not df_todas.empty and "fecha" in df_todas.columns) else pd.DataFrame()
total_hoy = float(df_hoy["total"].sum()) if not df_hoy.empty else 0.0

for k, v in [("carrito", []), ("cat_abierta", None), ("ver_detalle", False), ("vista_actual", "vender")]:
    if k not in st.session_state:
        st.session_state[k] = v

nav1, nav2 = st.columns(2)
if nav1.button("🛒 Vender / Menú", type="primary" if st.session_state.vista_actual == "vender" else "secondary", use_container_width=True):
    st.session_state.vista_actual = "vender"
    st.rerun()
if nav2.button(f"💰 Cuadre Hoy (Q{total_hoy:.0f})", type="primary" if st.session_state.vista_actual == "cuadre" else "secondary", use_container_width=True):
    st.session_state.vista_actual = "cuadre"
    st.rerun()

if st.session_state.vista_actual == "vender":
    total_actual = sum(item["Precio"] for item in st.session_state.carrito)
    cant_actual = len(st.session_state.carrito)
    st.markdown(f"<div style='background-color: #1E3A2F; padding: 10px; border-radius: 10px; text-align: center; border: 2px solid #2ECC71; margin: 8px 0 10px 0;'><span style='color: #A3E4D7; font-size: 14px; font-weight: bold;'>TOTAL DEL CLIENTE ({cant_actual} artículos)</span><br><span style='color: #FFFFFF; font-size: 40px; font-weight: 900;'>Q{total_actual:.2f}</span></div>", unsafe_allow_html=True)

    if cant_actual > 0:
        c1, c2, c3 = st.columns([2, 2, 1])
        if c1.button("✅ COBRAR", type="primary", use_container_width=True):
            ahora_c = datetime.now(zona_gt)
            df_c = pd.DataFrame(st.session_state.carrito)
            res = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
            trab = st.session_state.get("nombre_trabajador", "") or "Sin nombre"
            filas = [{"fecha": ahora_c.strftime("%d/%m/%Y"), "fecha_hora": ahora_c.strftime("%d/%m/%Y %I:%M:%S %p"), "trabajador": trab, "categoria": r["Categoría"], "producto": r["Producto"], "detalle": r["Detalle"], "cantidad": int(r["Cantidad"]), "total": float(r["Precio"] * r["Cantidad"])} for _, r in res.iterrows()]
            supabase.table("ventas").insert(filas).execute()
            st.session_state.carrito = []
            st.session_state.cat_abierta = None
            st.session_state.ver_detalle = False
            st.toast("¡Venta guardada en la nube!", icon="☁️")
            st.rerun()
        if c2.button("🔼 Cerrar" if st.session_state.ver_detalle else f"📝 Editar ({cant_actual})", use_container_width=True):
            st.session_state.ver_detalle = not st.session_state.ver_detalle
            st.rerun()
        if c3.button("🗑️", use_container_width=True):
            st.session_state.carrito = []
            st.session_state.ver_detalle = False
            st.rerun()

        if st.session_state.ver_detalle:
            with st.container(border=True):
                st.write("**🧾 Pedido actual:**")
                df_c = pd.DataFrame(st.session_state.carrito)
                resumen = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
                for idx, row in resumen.iterrows():
                    ct, cm, cp = st.columns([4, 1, 1])
                    ct.write(f"**{row['Cantidad']}x** {row['Detalle']} (Q{row['Precio']*row['Cantidad']:.0f})")
                    if cm.button("➖", key=f"m_{idx}", use_container_width=True):
                        for k, it in enumerate(st.session_state.carrito):
                            if it["Detalle"] == row["Detalle"]:
                                st.session_state.carrito.pop(k)
                                break
                        if not st.session_state.carrito:
                            st.session_state.ver_detalle = False
                        st.rerun()
                    if cp.button("➕", key=f"p_{idx}", use_container_width=True):
                        st.session_state.carrito.append({"Categoría": row["Categoría"], "Producto": row["Producto"], "Detalle": row["Detalle"], "Precio": row["Precio"]})
                        st.rerun()

    for cat, productos in menu.items():
        en_c = sum(1 for item in st.session_state.carrito if item["Categoría"] == cat)
        with st.expander(f"{cat} ✅ ({en_c})" if en_c > 0 else cat, expanded=(st.session_state.cat_abierta == cat)):
            cols = st.columns(2)
            for i, (prod, precio) in enumerate(productos.items()):
                cs = sum(1 for item in st.session_state.carrito if item["Detalle"] == f"{cat} - {prod}")
                if cols[i % 2].button(f"➕ {prod} ({cs})" if cs > 0 else f"➕ {prod} (Q{precio:.0f})", key=f"b_{cat}_{prod}", use_container_width=True):
                    st.session_state.cat_abierta = cat
                    st.session_state.carrito.append({"Categoría": cat, "Producto": prod, "Detalle": f"{cat} - {prod}", "Precio": precio})
                    st.rerun()

    st.text_input("👤 Nombre del colaborador:", key="nombre_trabajador", placeholder="Escribe tu nombre aquí")

elif st.session_state.vista_actual == "cuadre":
    st.subheader(f"💰 Cuadre de Hoy ({hoy_str})")
    if not df_hoy.empty:
        st.markdown(f"<div style='background-color: #1B2631; padding: 15px; border-radius: 10px; text-align: center; border: 2px solid #F1C40F; margin-bottom: 15px;'><span style='color: #F9E79F; font-size: 15px; font-weight: bold;'>EFECTIVO A ENTREGAR HOY</span><br><span style='color: #FFFFFF; font-size: 42px; font-weight: 900;'>Q{df_hoy['total'].sum():.2f}</span><br><span style='color: #D5DBDB; font-size: 14px;'>{int(df_hoy['cantidad'].sum())} productos vendidos hoy</span></div>", unsafe_allow_html=True)
        st.write("### 👤 Venta de Hoy por Colaborador")
        st.dataframe(df_hoy.groupby("trabajador")["total"].sum().reset_index().rename(columns={"trabajador": "Colaborador", "total": "Total (Q)"}), use_container_width=True, hide_index=True)
        st.write("### 📋 Detalle de Ventas de Hoy")
        st.dataframe(df_hoy[["fecha_hora", "trabajador", "detalle", "cantidad", "total"]], use_container_width=True, hide_index=True)
    else:
        st.info(f"Aún no hay ventas registradas hoy ({hoy_str}).")

    st.divider()
    st.subheader("📈 Historial General y Más Vendidos")
    if not df_todas.empty:
        c1, c2 = st.columns(2)
        c1.metric("💰 Total Acumulado", f"Q{df_todas['total'].sum():.2f}")
        c2.metric("🥤 Productos Totales", int(df_todas["cantidad"].sum()))
        st.write("### 🏆 Productos que Más se Mueven")
        st.bar_chart(df_todas.groupby("detalle")["cantidad"].sum().sort_values(ascending=False))
        st.write("### 📅 Ventas por Día")
        por_dia = df_todas.groupby("fecha")["total"].sum().reset_index()
        por_dia.columns = ["Fecha", "Total (Q)"]
        st.dataframe(por_dia, use_container_width=True, hide_index=True)
