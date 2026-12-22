import streamlit as st
import pandas as pd
import os
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="GLUP! - Punto de Venta", page_icon="🐒", layout="centered")

# HORA EXACTA DE GUATEMALA
zona_gt = ZoneInfo("America/Guatemala")
ahora = datetime.now(zona_gt)

# MOSTRAR IMAGEN SI YA LA SUBISTE A GITHUB
if os.path.exists("logo.png"):
    st.image("logo.png", use_container_width=True)

st.title("🐒 GLUP! - Punto de Venta")
st.caption(f"🕒 {ahora.strftime('%d/%m/%Y %I:%M %p')}")

# MENÚ COMPLETO DE GLUP!
menu = {
    "Aguas Frescas": {
        "Cremosa": 20.00,
        "Normal": 15.00
    },
    "Super Granizada": {
        "Chicle": 20.00,
        "Fresa-Coco": 20.00,
        "Dálmata": 20.00,
        "Hawaiana-Dulce": 20.00,
        "Piña Colada": 20.00,
        "De Temporada": 20.00
    },
    "Choco Frutas": {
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
    "Granizada": {
        "Coco": 15.00,
        "Cevichera": 15.00,
        "Fresa": 15.00,
        "Fruta": 15.00,
        "Hawaiana": 15.00,
        "Limón": 15.00,
        "Piña": 15.00,
        "Tamarindo": 15.00
    },
    "Tajinazo's": {
        "Coco": 12.00,
        "Fresa": 12.00,
        "Piña": 12.00,
        "Pepino": 12.00,
        "Sandía": 12.00
    },
    "Helados": {
        "Oreo": 10.00,
        "Fresa Crema": 10.00,
        "Verduras": 10.00,
        "Mora": 10.00,
        "Manía": 10.00,
        "Cremita": 10.00
    },
    "Raspados": {
        "Chicle": 10.00,
        "Coco": 10.00,
        "Fresa": 10.00,
        "Naranja": 10.00,
        "Piña": 10.00,
        "Tuti-Fruti": 10.00
    },
    "Snack's": {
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
if "cat_activa" not in st.session_state:
    st.session_state.cat_activa = "Aguas Frescas"

tab1, tab2 = st.tabs(["🛒 Cobrar / Pedido", "📊 Historial y Más Vendidos"])

with tab1:
    # MARCADOR GIGANTE SIEMPRE VISIBLE ARRIBA
    total_actual = sum(item["Precio"] for item in st.session_state.carrito)
    cant_actual = len(st.session_state.carrito)
    
    st.markdown(
        f"""
        <div style="background-color: #1E3A2F; padding: 15px; border-radius: 12px; text-align: center; border: 2px solid #2ECC71; margin-bottom: 15px;">
            <span style="color: #A3E4D7; font-size: 16px; font-weight: bold;">TOTAL DEL CLIENTE ({cant_actual} prod.)</span><br>
            <span style="color: #FFFFFF; font-size: 46px; font-weight: 900;">Q{total_actual:.2f}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    trabajador = st.text_input("👤 Trabajador:", placeholder="Escribe tu nombre")
    
    # 1. BOTONES DE CATEGORÍAS
    st.write("### 1️⃣ Toca una categoría:")
    categorias = list(menu.keys())
    cols_cat = st.columns(2)
    for i, cat in enumerate(categorias):
        tipo_boton = "primary" if st.session_state.cat_activa == cat else "secondary"
        if cols_cat[i % 2].button(cat, key=f"cat_{cat}", type=tipo_boton, use_container_width=True):
            st.session_state.cat_activa = cat
            st.rerun()

    st.divider()

    # 2. BOTONES DE PRODUCTOS / SABORES
    cat_actual = st.session_state.cat_activa
    st.write(f"### 2️⃣ Toca para agregar ({cat_actual}):")
    productos = menu[cat_actual]
    cols_prod = st.columns(2)
    for i, (prod, precio) in enumerate(productos.items()):
        etiqueta = f"➕ {prod}\n(Q{precio:.0f})"
        if cols_prod[i % 2].button(etiqueta, key=f"prod_{cat_actual}_{prod}", use_container_width=True):
            st.session_state.carrito.append({
                "Categoría": cat_actual,
                "Producto": prod,
                "Detalle": f"{cat_actual} - {prod}",
                "Precio": precio
            })
            st.rerun()

    st.divider()

    # 3. CARRITO DE LA VENTA ACTUAL CON BOTONES DE ELIMINAR
    st.write("### 🧾 Detalle del Pedido")
    if len(st.session_state.carrito) > 0:
        df_carrito = pd.DataFrame(st.session_state.carrito)
        resumen_pedido = df_carrito.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
        resumen_pedido["Subtotal (Q)"] = resumen_pedido["Precio"] * resumen_pedido["Cantidad"]
        
        for idx, row in resumen_pedido.iterrows():
            st.write(f"**{row['Cantidad']}x** {row['Detalle']} — **Q{row['Subtotal (Q)']:.2f}**")
            b1, b2, b3 = st.columns(3)
            
            # Restar 1 unidad
            if b1.button("➖ Quitar 1", key=f"menos_{idx}", use_container_width=True):
                for k, item in enumerate(st.session_state.carrito):
                    if item["Detalle"] == row["Detalle"]:
                        st.session_state.carrito.pop(k)
                        break
                st.rerun()
                
            # Sumar 1 unidad
            if b2.button("➕ Sumar 1", key=f"mas_{idx}", use_container_width=True):
                st.session_state.carrito.append({
                    "Categoría": row["Categoría"],
                    "Producto": row["Producto"],
                    "Detalle": row["Detalle"],
                    "Precio": row["Precio"]
                })
                st.rerun()
                
            # Eliminar todo ese producto del carrito
            if b3.button("🗑️ Eliminar", key=f"borrar_{idx}", use_container_width=True):
                st.session_state.carrito = [
                    item for item in st.session_state.carrito if item["Detalle"] != row["Detalle"]
                ]
                st.rerun()
            st.markdown("---")

        # NÚMERO GRANDE TAMBIÉN AL FINAL ANTES DE COBRAR
        st.markdown(
            f"<h1 style='text-align: center; color: #2ECC71;'>Total: Q{total_actual:.2f}</h1>",
            unsafe_allow_html=True
        )

        col_btn1, col_btn2 = st.columns(2)
        if col_btn1.button("✅ COBRAR Y GUARDAR", type="primary", use_container_width=True):
            hora_exacta = datetime.now(zona_gt).strftime("%d/%m/%Y %I:%M:%S %p")
            venta_id = len(st.session_state.ventas) + 1
            for _, row in resumen_pedido.iterrows():
                st.session_state.ventas.append({
                    "No. Venta": venta_id,
                    "Fecha y Hora": hora_exacta,
                    "Trabajador": trabajador if trabajador else "Sin nombre",
                    "Categoría": row["Categoría"],
                    "Producto": row["Producto"],
                    "Detalle": row["Detalle"],
                    "Cantidad": row["Cantidad"],
                    "Total (Q)": row["Subtotal (Q)"]
                })
            st.session_state.carrito = []
            st.success("¡Venta registrada con éxito!")
            st.rerun()

        if col_btn2.button("🗑️ Vaciar Todo", use_container_width=True):
            st.session_state.carrito = []
            st.rerun()
    else:
        st.info("Toca los botones de arriba para agregar productos al pedido.")

with tab2:
    st.subheader("Resumen de Ventas")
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
