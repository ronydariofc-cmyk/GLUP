import streamlit as st
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="GLUP - Control de Ventas", page_icon="🥤")

# HORA EXACTA DE GUATEMALA
zona_gt = ZoneInfo("America/Guatemala")
ahora = datetime.now(zona_gt)

st.title("🥤 GLUP - Registro de Ventas")
st.caption(f"Fecha y hora actual: {ahora.strftime('%d/%m/%Y %I:%M %p')}")

# MENÚ DE PRODUCTOS Y PRECIOS (Puedes cambiar los precios aquí)
menu = {
    "Granizada": 10.00,
    "Agua Fresca (16 oz)": 15.00,
    "Chocobanano": 5.00,
    "Chévere": 10.00,
    "Nachos con queso": 15.00,
    "Helado de Oreo": 10.00,
    "Danonino preparado": 8.00
}

# Memoria temporal para probar hoy
if "ventas" not in st.session_state:
    st.session_state.ventas = []

# PESTAÑAS PARA TRABAJADORES Y PARA TI
tab1, tab2 = st.tabs(["📝 Registrar Venta", "📊 Historial y Más Vendidos"])

with tab1:
    st.subheader("Nueva Venta")
    trabajador = st.text_input("Nombre del trabajador:", placeholder="Ej. Juan")
    producto = st.selectbox("¿Qué se vendió?", list(menu.keys()))
    cantidad = st.number_input("Cantidad:", min_value=1, value=1, step=1)
    
    precio_unit = menu[producto]
    total_venta = precio_unit * cantidad
    st.info(f"Total a cobrar: **Q{total_venta:.2f}**")
    
    if st.button("✅ Guardar Venta", use_container_width=True):
        hora_exacta = datetime.now(zona_gt).strftime("%d/%m/%Y %I:%M:%S %p")
        st.session_state.ventas.append({
            "Fecha y Hora": hora_exacta,
            "Trabajador": trabajador if trabajador else "Sin nombre",
            "Producto": producto,
            "Cantidad": cantidad,
            "Total (Q)": total_venta
        })
        st.success(f"¡Venta guardada! {cantidad}x {producto} - Q{total_venta:.2f}")

with tab2:
    st.subheader("Resumen del Día")
    if len(st.session_state.ventas) > 0:
        df = pd.DataFrame(st.session_state.ventas)
        
        # Total vendido
        total_dia = df["Total (Q)"].sum()
        st.metric("Total Vendido Hoy", f"Q{total_dia:.2f}")
        
        # Qué producto se mueve más
        st.write("### 🏆 Productos más vendidos")
        ranking = df.groupby("Producto")["Cantidad"].sum().sort_values(ascending=False)
        st.bar_chart(ranking)
        
        # Historial detallado
        st.write("### 📋 Historial exacto")
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("Aún no hay ventas registradas hoy.")
