import streamlit as st
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="GLUP! - Control de Ventas", page_icon="🐒")

# HORA EXACTA DE GUATEMALA
zona_gt = ZoneInfo("America/Guatemala")
ahora = datetime.now(zona_gt)

st.title("🐒 GLUP! - Registro de Ventas")
st.caption(f"Fecha y hora actual: {ahora.strftime('%d/%m/%Y %I:%M %p')}")

# MENÚ CON CATEGORÍAS, SUBMENÚS Y PRECIOS EXACTOS
menu = {
    "Aguas Frescas": {
        "Cremosa": 20.00,
        "Normal": 15.00
    },
    "Super Granizada (Q20)": {
        "Chicle": 20.00,
        "Fresa-Coco": 20.00,
        "Dálmata": 20.00,
        "Hawaiana-Dulce": 20.00,
        "Piña Colada": 20.00,
        "De Temporada": 20.00
    },
    "Choco Frutas (Q12)": {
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
    "Granizada (Q15)": {
        "Coco": 15.00,
        "Cevichera": 15.00,
        "Fresa": 15.00,
        "Fruta": 15.00,
        "Hawaiana": 15.00,
        "Limón": 15.00,
        "Piña": 15.00,
        "Tamarindo": 15.00
    },
    "Tajinazo's (Q12)": {
        "Coco": 12.00,
        "Fresa": 12.00,
        "Piña": 12.00,
        "Pepino": 12.00,
        "Sandía": 12.00
    },
    "Helados (Q10)": {
        "Oreo": 10.00,
        "Fresa Crema": 10.00,
        "Verduras": 10.00,
        "Mora": 10.00,
        "Manía": 10.00,
        "Cremita": 10.00
    },
    "Raspados (Q10)": {
        "Chicle": 10.00,
        "Coco": 10.00,
        "Fresa": 10.00,
        "Naranja": 10.00,
        "Piña": 10.00,
        "Tuti-Fruti": 10.00
    },
    "Snack's": {
        "Chévere": 15.00,
        "Combo Chévere (Chévere + Agua Normal)": 25.00,
        "Nachos": 20.00
    }
}

# Memoria temporal
if "ventas" not in st.session_state:
    st.session_state.ventas = []

tab1, tab2 = st.tabs(["📝 Registrar Venta", "📊 Historial y Más Vendidos"])

with tab1:
    st.subheader("Nueva Venta")
    trabajador = st.text_input("Nombre del trabajador:", placeholder="Ej. Juan")
    
    # 1. Elegir Categoría
    categoria = st.selectbox("1️⃣ Elige la categoría:", list(menu.keys()))
    
    # 2. Elegir Producto / Sabor según la categoría
    opciones_sub = menu[categoria]
    producto = st.selectbox("2️⃣ Elige el producto o sabor:", list(opciones_sub.keys()))
    
    # 3. Cantidad y Cálculo
    cantidad = st.number_input("3️⃣ Cantidad:", min_value=1, value=1, step=1)
    precio_unit = opciones_sub[producto]
    total_venta = precio_unit * cantidad
    
    st.info(f"Precio unitario: Q{precio_unit:.2f} | **Total a cobrar: Q{total_venta:.2f}**")
    
    if st.button("✅ Guardar Venta", use_container_width=True):
        hora_exacta = datetime.now(zona_gt).strftime("%d/%m/%Y %I:%M:%S %p")
        nombre_completo = f"{categoria.split(' (')[0]} - {producto}"
        
        st.session_state.ventas.append({
            "Fecha y Hora": hora_exacta,
            "Trabajador": trabajador if trabajador else "Sin nombre",
            "Categoría": categoria.split(' (')[0],
            "Producto": producto,
            "Detalle": nombre_completo,
            "Cantidad": cantidad,
            "Total (Q)": total_venta
        })
        st.success(f"¡Venta guardada! {cantidad}x {nombre_completo} (Q{total_venta:.2f})")

with tab2:
    st.subheader("Resumen de Ventas")
    if len(st.session_state.ventas) > 0:
        df = pd.DataFrame(st.session_state.ventas)
        
        # Métricas principales
        col1, col2 = st.columns(2)
        col1.metric("Total Vendido", f"Q{df['Total (Q)'].sum():.2f}")
        col2.metric("Productos Vendidos", int(df["Cantidad"].sum()))
        
        # Qué producto se mueve más
        st.write("### 🏆 Productos que más se mueven")
        ranking = df.groupby("Detalle")["Cantidad"].sum().sort_values(ascending=False)
        st.bar_chart(ranking)
        
        # Historial exacto
        st.write("### 📋 Historial con Fecha y Hora")
        st.dataframe(df[["Fecha y Hora", "Trabajador", "Detalle", "Cantidad", "Total (Q)"]], use_container_width=True)
    else:
        st.warning("Aún no hay ventas registradas.")
