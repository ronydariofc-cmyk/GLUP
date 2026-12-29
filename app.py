import streamlit as st
import pandas as pd
import os
from datetime import datetime
from zoneinfo import ZoneInfo
from supabase import create_client

st.set_page_config(page_title="GLUP! - Punto de Venta", page_icon="🐒", layout="centered")
st.markdown("<style>.block-container { padding-top: 3.5rem !important; padding-bottom: 5rem !important; } div[data-testid='stExpander'] details summary p { font-size: 18px; font-weight: bold; }</style>", unsafe_allow_html=True)

USUARIOS = {
    "1234": {"nombre": "Dueño (Admin)", "rol": "admin"},
    "1111": {"nombre": "Empleado 1", "rol": "empleado"},
    "2222": {"nombre": "Empleado 2", "rol": "empleado"}
}

@st.cache_resource
def iniciar_supabase():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

supabase = iniciar_supabase()
zona_gt = ZoneInfo("America/Guatemala")
ahora = datetime.now(zona_gt)
hoy_str = ahora.strftime("%d/%m/%Y")

for k, v in [("carrito", []), ("ver_detalle", False), ("vista_actual", "vender"), ("usuario_actual", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

if os.path.exists("logo.png"):
    st.image("logo.png", use_container_width=True)

if st.session_state.usuario_actual is None:
    st.subheader("🔐 Iniciar Sesión - GLUP!")
    with st.form("login_form"):
        pin_ingresado = st.text_input("Ingresa tu PIN de 4 dígitos:", type="password", max_chars=4)
        entrar = st.form_submit_button("Entrar", type="primary", use_container_width=True)
        if entrar:
            if pin_ingresado in USUARIOS:
                st.session_state.usuario_actual = USUARIOS[pin_ingresado]
                st.session_state.vista_actual = "vender"
                st.rerun()
            else:
                st.error("❌ PIN incorrecto. Intenta de nuevo.")
    st.stop()

usuario = st.session_state.usuario_actual
es_admin = (usuario["rol"] == "admin")

u1, u2 = st.columns([3, 1])
u1.write(f"👤 **{usuario['nombre']}**")
if u2.button("Salir", use_container_width=True):
    st.session_state.usuario_actual = None
    st.session_state.carrito = []
    st.rerun()

menu = {
    "🥤 Aguas Frescas": {"Cremosa": 20.0, "Normal": 15.0},
    "🍧 Super Granizada (Q20)": {"Chicle": 20.0, "Fresa-Coco": 20.0, "Dálmata": 20.0, "Hawaiana-Dulce": 20.0, "Piña Colada": 20.0, "De Temporada": 20.0},
    "🍌 Choco Frutas (Q12)": {"Banano": 12.0, "Coco": 12.0, "Fresa": 12.0, "Kiwi": 12.0, "Melocotón": 12.0, "Melón": 12.0, "Papaya": 12.0, "Piña": 12.0, "Pan": 12.0, "Sandía": 12.0},
    "🧊 Granizada (Q15)": {"Coco": 15.0, "Cevichera": 15.0, "Fresa": 15.0, "Fruta": 15.0, "Hawaiana": 15.0, "Limón": 15.0, "Piña": 15.0, "Tamarindo": 15.0},
    "🌶️ Tajinazo's (Q12)": {"Coco": 12.0, "Fresa": 12.0, "Piña": 12.0, "Pepino": 12.0, "Sandía": 12.0},
    "🍦 Helados (Q10)": {"Oreo": 10.0, "Fresa Crema": 10.0, "Verduras": 10.0, "Mora": 10.0, "Manía": 10.0, "Piña": 10.0, "Cremita": 10.0},
    "🍨 Helados (Q5)": {"Fresa": 5.0, "Piña": 5.0, "Cremita": 5.0, "Mora": 5.0, "Verduras": 5.0, "Manía": 5.0},
    "🍧 Raspados (Q10)": {"Chicle": 10.0, "Coco": 10.0, "Fresa": 10.0, "Naranja": 10.0, "Piña": 10.0, "Tuti-Fruti": 10.0},
    "🌮 Snack's": {"Chévere": 15.0, "Combo Chévere": 25.0, "Nachos": 20.0}
}

def agregar_item(cat, prod, precio):
    st.session_state.carrito.append({
        "Categoría": cat,
        "Producto": prod,
        "Detalle": f"{cat} - {prod}",
        "Precio": precio
    })

if es_admin:
    ventas_nube = supabase.table("ventas").select("*").order("id", desc=True).limit(100000).execute().data
    df_todas = pd.DataFrame(ventas_nube) if len(ventas_nube) > 0 else pd.DataFrame()
    df_hoy = df_todas[df_todas["fecha"] == hoy_str] if (not df_todas.empty and "fecha" in df_todas.columns) else pd.DataFrame()
    total_hoy = float(df_hoy["total"].sum()) if not df_hoy.empty else 0.0

    nav1, nav2 = st.columns(2)
    if nav1.button("🛒 Vender / Menú", type="primary" if st.session_state.vista_actual == "vender" else "secondary", use_container_width=True):
        st.session_state.vista_actual = "vender"
        st.rerun()
    if nav2.button(f"💰 Cuadre Hoy (Q{total_hoy:.0f})", type="primary" if st.session_state.vista_actual == "cuadre" else "secondary", use_container_width=True):
        st.session_state.vista_actual = "cuadre"
        st.rerun()
else:
    st.session_state.vista_actual = "vender"
if st.session_state.vista_actual == "vender":
    total_actual = sum(item["Precio"] for item in st.session_state.carrito)
    cant_actual = len(st.session_state.carrito)
    st.markdown(f"<div style='background-color: #1E3A2F; padding: 10px; border-radius: 10px; text-align: center; border: 2px solid #2ECC71; margin: 8px 0 10px 0;'><span style='color: #A3E4D7; font-size: 14px; font-weight: bold;'>TOTAL DEL CLIENTE ({cant_actual} artículos)</span><br><span style='color: #FFFFFF; font-size: 40px; font-weight: 900;'>Q{total_actual:.2f}</span></div>", unsafe_allow_html=True)

    if es_admin:
        fecha_sel = st.date_input("📅 Fecha de la venta:", value=ahora.date(), format="DD/MM/YYYY")
        fecha_registro_str = fecha_sel.strftime("%d/%m/%Y")
        if fecha_registro_str != hoy_str:
            st.warning(f"⚠️ Registrando venta atrasada con fecha: **{fecha_registro_str}**")
    else:
        fecha_registro_str = hoy_str

    if cant_actual > 0:
        c1, c2, c3 = st.columns([2, 2, 1])
        if c1.button("✅ COBRAR", type="primary", use_container_width=True):
            ahora_c = datetime.now(zona_gt)
            hora_str = ahora_c.strftime("%I:%M:%S %p") if fecha_registro_str == hoy_str else "Registro atrasado"
            df_c = pd.DataFrame(st.session_state.carrito)
            res = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
            filas = [{"fecha": fecha_registro_str, "fecha_hora": f"{fecha_registro_str} {hora_str}", "trabajador": usuario["nombre"], "categoria": r["Categoría"], "producto": r["Producto"], "detalle": r["Detalle"], "cantidad": int(r["Cantidad"]), "total": float(r["Precio"] * r["Cantidad"])} for _, r in res.iterrows()]
            supabase.table("ventas").insert(filas).execute()
            st.session_state.carrito = []
            st.session_state.ver_detalle = False
            st.toast("¡Venta confirmada y guardada!", icon="✅")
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
                st.write("**🧾 Pedido actual (antes de confirmar):**")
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
        with st.expander(f"{cat} ✅ ({en_c})" if en_c > 0 else cat, expanded=(en_c > 0)):
            cols = st.columns(2)
            for i, (prod, precio) in enumerate(productos.items()):
                cs = sum(1 for item in st.session_state.carrito if item["Detalle"] == f"{cat} - {prod}")
                cols[i % 2].button(
                    f"➕ {prod} ({cs})" if cs > 0 else f"➕ {prod} (Q{precio:.0f})",
                    key=f"b_{cat}_{prod}",
                    on_click=agregar_item,
                    args=(cat, prod, precio),
                    use_container_width=True
                )

elif st.session_state.vista_actual == "cuadre" and es_admin:
    st.subheader(f"💰 Cuadre de Hoy ({hoy_str})")
    if not df_hoy.empty:
        st.markdown(f"<div style='background-color: #1B2631; padding: 15px; border-radius: 10px; text-align: center; border: 2px solid #F1C40F; margin-bottom: 15px;'><span style='color: #F9E79F; font-size: 15px; font-weight: bold;'>EFECTIVO A ENTREGAR HOY</span><br><span style='color: #FFFFFF; font-size: 42px; font-weight: 900;'>Q{df_hoy['total'].sum():.2f}</span><br><span style='color: #D5DBDB; font-size: 14px;'>{int(df_hoy['cantidad'].sum())} productos vendidos hoy</span></div>", unsafe_allow_html=True)
        st.write("### 👤 Venta de Hoy por Colaborador")
        st.dataframe(df_hoy.groupby("trabajador")["total"].sum().reset_index().rename(columns={"trabajador": "Colaborador", "total": "Total (Q)"}), use_container_width=True, hide_index=True)
        st.write("### 📋 Detalle de Ventas de Hoy")
        st.dataframe(df_hoy[["id", "fecha_hora", "trabajador", "detalle", "cantidad", "total"]], use_container_width=True, hide_index=True)
    else:
        st.info(f"Aún no hay ventas registradas hoy ({hoy_str}).")

    st.markdown("---")
    st.subheader("📈 Historial General y Más Vendidos")
    if not df_todas.empty:
        c1, c2 = st.columns(2)
        c1.metric("💰 Total Acumulado", f"Q{df_todas['total'].sum():.2f}")
        c2.metric("🥤 Productos Totales", int(df_todas["cantidad"].sum()))

        "##st.write("### 🏆 Productos que Más se Mueven")

            mas_vendidos = df_todas.groupby("detalle").agg(
            Vendidos=("cantidad", "sum"),
            Total_Q=("total", "sum")
        ).sort_values(by="Vendidos", ascending=False).reset_index()
        mas_vendidos.columns = ["Producto Completo", "Cantidad Vendida", "Total Generado (Q)"]
        colores = ["#1E3A2F", "#1B4F72", "#4A235A", "#7E5109", "#145A32", "#154360"]
        tabla_color = mas_vendidos.style.apply(
            lambda r: [f"background-color: {colores[r.name % len(colores)]}; color: white; font-weight: bold"] * len(r),
            axis=1
        ).format({"Total Generado (Q)": "Q{:.2f}"})
        st.dataframe(tabla_color, use_container_width=True, hide_index=True)

        st.write("### 📅 Ventas por Día")
        por_dia = df_todas.groupby("fecha")["total"].sum().reset_index()
        por_dia.columns = ["Fecha", "Total (Q)"]
        st.dataframe(por_dia, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("🛠️ Corregir o Eliminar un Registro")
        opciones = {f"ID #{r['id']} | {r['fecha']} | {r['detalle']} ({r['cantidad']}x - Q{r['total']:.0f})": r["id"] for _, r in df_todas.head(50).iterrows()}
        sel_texto = st.selectbox("Selecciona el registro a modificar (últimos 50):", list(opciones.keys()))
        id_sel = opciones[sel_texto]
        filas_filtradas = df_todas.loc[df_todas["id"] == id_sel]
        reg_actual = filas_filtradas.squeeze()

        with st.expander("✏️ Editar cantidad o fecha de este registro"):
            nueva_cant = st.number_input("Nueva cantidad:", min_value=1, value=int(reg_actual["cantidad"]))
            precio_unit = float(reg_actual["total"]) / int(reg_actual["cantidad"])
            nueva_fecha = st.text_input("Fecha (DD/MM/AAAA):", value=str(reg_actual["fecha"]))
            if st.button("💾 Guardar Cambios", type="primary", use_container_width=True):
                supabase.table("ventas").update({"cantidad": int(nueva_cant), "total": float(precio_unit * nueva_cant), "fecha": nueva_fecha}).eq("id", int(id_sel)).execute()
                st.success("✅ Registro actualizado.")
                st.rerun()

        if st.button("🗑️ Eliminar este registro permanentemente", type="secondary", use_container_width=True):
            supabase.table("ventas").delete().eq("id", int(id_sel)).execute()
            st.warning("🗑️ Registro eliminado.")
            st.rerun()
