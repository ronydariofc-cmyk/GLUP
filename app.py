import streamlit as st
import pandas as pd
import os
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="GLUP! - Punto de Venta", page_icon="🐒", layout="centered")

# ESTILOS PARA COMPACTAR LA PANTALLA EN CELULAR
st.markdown("""
    <style>
    .block-container { padding-top: 1rem; padding-bottom: 1rem; }
    div[data-testid="stExpander"] details summary p { font-size: 18px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# HORA EXACTA DE GUATEMALA
zona_gt = ZoneInfo("America/Guatemala")
ahora = datetime.now(zona_gt)

if os.path.exists("logo.png"):
    st.image("logo.png", use_container_width=True)

# MENÚ COMPLETO DE GLUP!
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

# MEMORIA DE LA APP
if "ventas" not in st.session_state:
    st.session_state.ventas = []
if "carrito" not in st.session_state:
    st.session_state.carrito = []
if "cat_abierta" not in st.session_state:
    st.session_state.cat_abierta = None

tab1, tab2, tab3 = st.tabs(["🛒 Menú Rápido", "🧾 Ver / Editar Pedido", "📊 Historial"])

with tab1:
    # MARCADOR GIGANTE SIEMPRE ARRIBA
    total_actual = sum(item["Precio"] for item in st.session_state.carrito)
    cant_actual = len(st.session_state.carrito)
    
    st.markdown(
        f"""
        <div style="background-color: #1E3A2F; padding: 10px; border-radius: 10px; text-align: center; border: 2px solid #2ECC71; margin-bottom: 10px;">
            <span style="color: #A3E4D7; font-size: 14px; font-weight: bold;">TOTAL DEL CLIENTE ({cant_actual} artículos)</span><br>
            <span style="color: #FFFFFF; font-size: 40px; font-weight: 900;">Q{total_actual:.2f}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # BOTONES DE COBRAR / VACIAR JUSTO DEBAJO DEL TOTAL (SIN BAJAR)
    if cant_actual > 0:
        c_cobrar, c_vaciar = st.columns([2, 1])
        if c_cobrar.button("✅ COBRAR AHORA", type="primary", use_container_width=True):
            hora_exacta = datetime.now(zona_gt).strftime("%d/%m/%Y %I:%M:%S %p")
            venta_id = len(st.session_state.ventas) + 1
            df_c = pd.DataFrame(st.session_state.carrito)
            res = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
            
            trabajador_actual = st.session_state.get("nombre_trabajador", "")
            for _, row in res.iterrows():
                st.session_state.ventas.append({
                    "No. Venta": venta_id,
                    "Fecha y Hora": hora_exacta,
                    "Trabajador": trabajador_actual if trabajador_actual else "Sin nombre",
                    "Categoría": row["Categoría"],
                    "Producto": row["Producto"],
                    "Detalle": row["Detalle"],
                    "Cantidad": row["Cantidad"],
                    "Total (Q)": row["Precio"] * row["Cantidad"]
                })
            st.session_state.carrito = []
            st.session_state.cat_abierta = None
            st.toast("¡Venta cobrada y guardada!", icon="💰")
            st.rerun()
            
        if c_vaciar.button("🗑️ Limpiar", use_container_width=True):
            st.session_state.carrito = []
            st.rerun()

    # TÍTULOS DESPLEGABLES (ACORDEÓN)
    for cat, productos in menu.items():
        # Contar cuántos productos de esta categoría lleva en el carrito
        en_carrito = sum(1 for item in st.session_state.carrito if item["Categoría"] == cat)
        titulo_expander = f"{cat}  ✅ ({en_carrito})" if en_carrito > 0 else cat
        
        esta_abierto = (st.session_state.cat_abierta == cat)
        with st.expander(titulo_expander, expanded=esta_abierto):
            cols = st.columns(2)
            for i, (prod, precio) in enumerate(productos.items()):
                # Contar cuántos de este sabor específico lleva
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

    st.text_input("👤 Nombre del trabajador:", key="nombre_trabajador", placeholder="Escribe tu nombre aquí")

with tab2:
    st.subheader("🧾 Editar o Quitar Productos")
    if len(st.session_state.carrito) > 0:
        df_carrito = pd.DataFrame(st.session_state.carrito)
        resumen_pedido = df_carrito.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
        resumen_pedido["Subtotal (Q)"] = resumen_pedido["Precio"] * resumen_pedido["Cantidad"]
        
        for idx, row in resumen_pedido.iterrows():
            st.write(f"**{row['Cantidad']}x** {row['Detalle']} — **Q{row['Subtotal (Q)']:.2f}**")
            b1, b2, b3 = st.columns(3)
            if b1.button("➖ Quitar 1", key=f"menos_{idx}", use_container_width=True):
                for k, item in enumerate(st.session_state.carrito):
                    if item["Detalle"] == row["Detalle"]:
                        st.session_state.carrito.pop(k)
                        break
                st.rerun()
            if b2.button("➕ Sumar 1", key=f"mas_{idx}", use_container_width=True):
                st.session_state.carrito.append({
                    "Categoría": row["Categoría"],
                    "Producto": row["Producto"],
                    "Detalle": row["Detalle"],
                    "Precio": row["Precio"]
                })
                st.rerun()
            if b3.button("🗑️ Eliminar", key=f"borrar_{idx}", use_container_width=True):
                st.session_state.carrito = [
                    item for item in st.session_state.carrito if item["Detalle"] != row["Detalle"]
                ]
                st.rerun()
            st.divider()
    else:
        st.info("El carrito está vacío. Agrega productos desde la pestaña 'Menú Rápido'.")

with tab3:
    st.subheader("📊 Resumen de Ventas")
    st.caption(f"🕒 Hora actual: {ahora.strftime('%d/%m/%Y %I:%M %p')}")
    if len(st.session_state.ventas) > 0:
        df = pd.DataFrame(st.session_state.ventas)
        
        c1, c2 = st.columns(2)
        c1.metric("💰 Total Vendido", f"Q{df['Total (Q)'].sum():.2f}")
        c2.metric("🥤 Productos Vendidos", int(df["Cantidad"].sum()))
        
        st.write("### 🏆 Productos que más se mueven")
        ranking = df.groupby("Detalle")["Cantidad"].sum().sort_values(ascending=False)
        st.bar_chart(ranking)
        
        st.write("### 📋 Historial Exacto")
        st.dataframe(df[["Fecha y Hora", "Trabajador", "Detalle", "Cantidad", "Total (Q)"]], use_container_width=True)
    else:
        st.warning("Aún no hay ventas guardadas.")
