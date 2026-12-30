import streamlit as st
import pandas as pd
import os
from datetime import datetime
from zoneinfo import ZoneInfo
from supabase import create_client

st.set_page_config(page_title="GLUP! - Punto de Venta", page_icon="🐒", layout="centered")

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

for k, v in [("carrito", []), ("vista_actual", "vender"), ("usuario_actual", None), ("orden_abierta", False), ("cat_activa", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

en_venta = (st.session_state.usuario_actual is not None and st.session_state.vista_actual == "vender")
en_venta = (st.session_state.usuario_actual is not None and st.session_state.vista_actual == "vender")
pad_top = "10.5rem" if (en_venta and len(st.session_state.carrito) > 0) else ("7.8rem" if en_venta else "3.5rem")

st.markdown(f"""<style>
.block-container {{ padding-top: {pad_top} !important; padding-bottom: 5rem !important; }}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.marca-flotante),
div[data-testid="stVerticalBlock"] > div[style*="border"]:has(.marca-flotante) {{
    position: fixed !important;
    top: 62px !important;
    left: 10px !important;
    right: 10px !important;
    z-index: 9999 !important;
    background-color: #162B22 !important;
    border: 2px solid #2ECC71 !important;
    border-radius: 12px !important;
    padding: 8px 10px !important;
    box-shadow: 0 6px 18px rgba(0,0,0,0.85) !important;
    height: auto !important;
    max-height: 65vh !important;
    overflow-y: auto !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.marca-flotante) [data-testid="stHorizontalBlock"],
div[data-testid="stVerticalBlock"] > div[style*="border"]:has(.marca-flotante) [data-testid="stHorizontalBlock"] {{
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 6px !important;
    width: 100% !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.marca-flotante) [data-testid="stColumn"],
div[data-testid="stVerticalBlock"] > div[style*="border"]:has(.marca-flotante) [data-testid="stColumn"] {{
    width: auto !important;
    min-width: 0 !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.marca-flotante) [data-testid="stColumn"]:first-child,
div[data-testid="stVerticalBlock"] > div[style*="border"]:has(.marca-flotante) [data-testid="stColumn"]:first-child {{
    flex: 1 1 auto !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.marca-flotante) [data-testid="stColumn"]:not(:first-child),
div[data-testid="stVerticalBlock"] > div[style*="border"]:has(.marca-flotante) [data-testid="stColumn"]:not(:first-child) {{
    flex: 0 0 42px !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.marca-flotante) button,
div[data-testid="stVerticalBlock"] > div[style*="border"]:has(.marca-flotante) button {{
    padding: 0px 4px !important;
    min-height: 32px !important;
    height: 32px !important;
    font-size: 13px !important;
}}

</style>""", unsafe_allow_html=True)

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
    st.session_state.orden_abierta = False
    st.session_state.cat_activa = None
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
    st.session_state.cat_activa = cat
    st.session_state.carrito.append({
        "Categoría": cat,
        "Producto": prod,
        "Detalle": f"{cat} - {prod}",
        "Precio": precio
    })

def quitar_item(detalle):
    for k, it in enumerate(st.session_state.carrito):
        if it["Detalle"] == detalle:
            st.session_state.carrito.pop(k)
            break
    if len(st.session_state.carrito) == 0:
        st.session_state.orden_abierta = False

def vaciar_carrito():
    st.session_state.carrito = []
    st.session_state.orden_abierta = False
    st.session_state.cat_activa = None

def alternar_orden():
    st.session_state.orden_abierta = not st.session_state.orden_abierta

def alternar_cat(cat):
    st.session_state.cat_activa = None if st.session_state.cat_activa == cat else cat

if es_admin:
    ventas_nube = supabase.table("ventas").select("*").order("id", desc=True).limit(100000).execute().data
    df_todas = pd.DataFrame(ventas_nube) if len(ventas_nube) > 0 else pd.DataFrame()
    df_hoy = df_todas[df_todas["fecha"] == hoy_str] if (not df_todas.empty and "fecha" in df_todas.columns) else pd.DataFrame()
    ventas_hoy_num = float(df_hoy["total"].sum()) if not df_hoy.empty else 0.0

    gastos_nube = supabase.table("gastos").select("*").order("id", desc=True).limit(100000).execute().data
    df_gastos = pd.DataFrame(gastos_nube) if len(gastos_nube) > 0 else pd.DataFrame()
    if not df_gastos.empty and "fecha" in df_gastos.columns:
        df_gastos_caja_hoy = df_gastos[(df_gastos["fecha"] == hoy_str) & (~df_gastos["motivo"].str.startswith("[Fondo]", na=False))]
    else:
        df_gastos_caja_hoy = pd.DataFrame()
    gastos_hoy_num = float(df_gastos_caja_hoy["monto"].sum()) if not df_gastos_caja_hoy.empty else 0.0
    neto_hoy = ventas_hoy_num - gastos_hoy_num

    nav1, nav2 = st.columns(2)
    if nav1.button("🛒 Vender / Menú", type="primary" if st.session_state.vista_actual == "vender" else "secondary", use_container_width=True):
        st.session_state.vista_actual = "vender"
        st.rerun()
    if nav2.button(f"💰 Caja Hoy (Q{neto_hoy:.0f})", type="primary" if st.session_state.vista_actual == "cuadre" else "secondary", use_container_width=True):
        st.session_state.vista_actual = "cuadre"
        st.rerun()
else:
    st.session_state.vista_actual = "vender"
if st.session_state.vista_actual == "vender":
    total_actual = sum(item["Precio"] for item in st.session_state.carrito)
    cant_actual = len(st.session_state.carrito)

    with st.container(border=True):
        if cant_actual > 0:
            top1, top2 = st.columns([5, 1])
            top1.markdown(f"<div class='marca-flotante' style='text-align: center; padding-bottom: 4px;'><span style='color: #A3E4D7; font-size: 11px; font-weight: bold;'>TOTAL ({cant_actual})</span><br><span style='color: #FFFFFF; font-size: 24px; font-weight: 900; line-height: 1.3;'>Q{total_actual:.2f}</span></div>", unsafe_allow_html=True)
            top2.button("🗑️", key="vaciar_top", on_click=vaciar_carrito, use_container_width=True)

            texto_btn = f"🔼 Ocultar ({cant_actual})" if st.session_state.orden_abierta else f"🔽 Ver orden ({cant_actual})"
            st.button(texto_btn, on_click=alternar_orden, use_container_width=True)

            if st.session_state.orden_abierta:
                df_c = pd.DataFrame(st.session_state.carrito)
                resumen = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
                for idx, row in resumen.iterrows():
                    ct, cm, cp = st.columns([6, 1, 1])
                    ct.markdown(f"<div style='font-size: 13px; color: #FFFFFF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;'><b>{row['Cantidad']}x</b> {row['Producto']} • <b>Q{row['Precio']*row['Cantidad']:.0f}</b></div>", unsafe_allow_html=True)
                    cm.button("➖", key=f"m_{idx}", on_click=quitar_item, args=(row["Detalle"],), use_container_width=True)
                    cp.button("➕", key=f"p_{idx}", on_click=agregar_item, args=(row["Categoría"], row["Producto"], row["Precio"]), use_container_width=True)
        else:
            st.markdown("<div class='marca-flotante' style='text-align: center; padding-bottom: 4px;'><span style='color: #A3E4D7; font-size: 11px; font-weight: bold;'>TOTAL DEL CLIENTE (0)</span><br><span style='color: #FFFFFF; font-size: 24px; font-weight: 900; line-height: 1.3;'>Q0.00</span></div>", unsafe_allow_html=True)

    if es_admin:
        fecha_sel = st.date_input("📅 Fecha de la venta:", value=ahora.date(), format="DD/MM/YYYY")
        fecha_registro_str = fecha_sel.strftime("%d/%m/%Y")
        if fecha_registro_str != hoy_str:
            st.warning(f"⚠️ Registrando movimiento atrasado con fecha: **{fecha_registro_str}**")
    else:
        fecha_registro_str = hoy_str

    if cant_actual > 0:
        with st.container(border=True):
            pago_con = st.number_input("💵 Cliente paga con (Q):", min_value=0.0, value=float(total_actual), step=5.0)
            if pago_con >= total_actual:
                vuelto = pago_con - total_actual
                st.markdown(f"<div style='background-color: #154360; padding: 8px; border-radius: 8px; text-align: center;'><span style='color: #AED6F1; font-size: 14px;'>VUELTO A ENTREGAR:</span> <span style='color: #FFFFFF; font-size: 26px; font-weight: 900;'>Q{vuelto:.2f}</span></div>", unsafe_allow_html=True)
            else:
                falta = total_actual - pago_con
                st.warning(f"⚠️ Faltan **Q{falta:.2f}** para completar el cobro.")

        if st.button("✅ COBRAR Y GUARDAR VENTA", type="primary", use_container_width=True):
            ahora_c = datetime.now(zona_gt)
            hora_str = ahora_c.strftime("%I:%M:%S %p") if fecha_registro_str == hoy_str else "Registro atrasado"
            df_c = pd.DataFrame(st.session_state.carrito)
            res = df_c.groupby(["Categoría", "Producto", "Detalle", "Precio"]).size().reset_index(name="Cantidad")
            filas = [{"fecha": fecha_registro_str, "fecha_hora": f"{fecha_registro_str} {hora_str}", "trabajador": usuario["nombre"], "categoria": r["Categoría"], "producto": r["Producto"], "detalle": r["Detalle"], "cantidad": int(r["Cantidad"]), "total": float(r["Precio"] * r["Cantidad"])} for _, r in res.iterrows()]
            supabase.table("ventas").insert(filas).execute()
            st.session_state.carrito = []
            st.session_state.orden_abierta = False
            st.session_state.cat_activa = None
            st.toast("¡Venta confirmada y guardada!", icon="✅")
            st.rerun()

    for cat, productos in menu.items():
        en_c = sum(1 for item in st.session_state.carrito if item["Categoría"] == cat)
        esta_abierta = (st.session_state.cat_activa == cat)
        flecha = "🔽" if esta_abierta else "▶️"
        etiqueta = f"{flecha} {cat} ✅ ({en_c})" if en_c > 0 else f"{flecha} {cat}"
        st.button(
            etiqueta,
            key=f"cat_btn_{cat}",
            on_click=alternar_cat,
            args=(cat,),
            type="primary" if esta_abierta else "secondary",
            use_container_width=True
        )
        if esta_abierta:
            with st.container(border=True):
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

    if es_admin:
        st.markdown("---")
        with st.expander("💸 Registrar Gasto / Salida de Dinero (Solo Admin)"):
            with st.form("form_gasto", clear_on_submit=True):
                fecha_g_sel = st.date_input("📅 Fecha del gasto:", value=ahora.date(), format="DD/MM/YYYY")
                fecha_g_str = fecha_g_sel.strftime("%d/%m/%Y")
                fuente_g = st.radio(
                    "¿De dónde salió el dinero?",
                    ["🏦 Dinero Guardado / Otros Días (no altera caja de hoy)", "💵 Caja de Hoy (se resta del cuadre de hoy)"],
                    index=0
                )
                motivo_gasto = st.text_input("Motivo del gasto (ej. Hielo, fruta, bolsas):")
                monto_gasto = st.number_input("Monto gastado (Q):", min_value=1.0, step=1.0)
                guardar_gasto = st.form_submit_button("💾 Guardar Gasto", type="primary", use_container_width=True)
                if guardar_gasto:
                    if motivo_gasto.strip() != "":
                        ahora_g = datetime.now(zona_gt)
                        hora_g = ahora_g.strftime("%I:%M:%S %p") if fecha_g_str == hoy_str else "Registro atrasado"
                        prefijo = "[Fondo] " if fuente_g.startswith("🏦") else ""
                        supabase.table("gastos").insert({
                            "fecha": fecha_g_str,
                            "fecha_hora": f"{fecha_g_str} {hora_g}",
                            "trabajador": usuario["nombre"],
                            "motivo": f"{prefijo}{motivo_gasto.strip()}",
                            "monto": float(monto_gasto)
                        }).execute()
                        st.toast("💸 Gasto registrado correctamente", icon="✅")
                        st.rerun()
                    else:
                        st.error("Escribe el motivo del gasto.")
elif st.session_state.vista_actual == "cuadre" and es_admin:
    st.subheader(f"💰 Cuadre de Hoy ({hoy_str})")
    st.markdown(f"<div style='background-color: #1B2631; padding: 15px; border-radius: 10px; text-align: center; border: 2px solid #F1C40F; margin-bottom: 15px;'><span style='color: #F9E79F; font-size: 15px; font-weight: bold;'>EFECTIVO EN CAJA DE HOY</span><br><span style='color: #FFFFFF; font-size: 42px; font-weight: 900;'>Q{neto_hoy:.2f}</span><br><span style='color: #D5DBDB; font-size: 14px;'>Vendido hoy: Q{ventas_hoy_num:.2f}  |  Gastos de caja hoy: -Q{gastos_hoy_num:.2f}</span></div>", unsafe_allow_html=True)

    if not df_hoy.empty:
        st.write("### 👤 Venta de Hoy por Colaborador")
        st.dataframe(df_hoy.groupby("trabajador")["total"].sum().reset_index().rename(columns={"trabajador": "Colaborador", "total": "Total (Q)"}), use_container_width=True, hide_index=True)
        st.write("### 📋 Detalle de Ventas de Hoy")
        st.dataframe(df_hoy[["id", "fecha_hora", "trabajador", "detalle", "cantidad", "total"]], use_container_width=True, hide_index=True)
    else:
        st.info(f"Aún no hay ventas registradas hoy ({hoy_str}).")

    if not df_gastos_caja_hoy.empty:
        st.write("### 💸 Gastos Tomados de la Caja de Hoy")
        st.dataframe(df_gastos_caja_hoy[["id", "fecha_hora", "trabajador", "motivo", "monto"]], use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("📈 Balance Total Acumulado y Excel")
    if not df_todas.empty:
        total_ventas_gen = float(df_todas["total"].sum())
        total_gastos_gen = float(df_gastos["monto"].sum()) if not df_gastos.empty else 0.0
        efectivo_acumulado = total_ventas_gen - total_gastos_gen

        c1, c2, c3 = st.columns(3)
        c1.metric("💰 Total Vendido", f"Q{total_ventas_gen:.0f}")
        c2.metric("💸 Total Gastos", f"Q{total_gastos_gen:.0f}")
        c3.metric("🏦 Neto Disponible", f"Q{efectivo_acumulado:.0f}")

        st.write("### 📥 Descargar Reportes para Excel")
        d1, d2 = st.columns(2)
        csv_ventas = df_todas.to_csv(index=False).encode("utf-8-sig")
        d1.download_button("⬇️ Descargar Ventas (.csv)", data=csv_ventas, file_name=f"GLUP_Ventas_{hoy_str.replace('/', '-')}.csv", mime="text/csv", use_container_width=True)
        if not df_gastos.empty:
            csv_gastos = df_gastos.to_csv(index=False).encode("utf-8-sig")
            d2.download_button("⬇️ Descargar Gastos (.csv)", data=csv_gastos, file_name=f"GLUP_Gastos_{hoy_str.replace('/', '-')}.csv", mime="text/csv", use_container_width=True)

        st.write("### 🏆 Productos que Más se Mueven")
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

        st.write("### 📅 Resumen por Día (Ventas y Gastos)")
        v_dia = df_todas.groupby("fecha")["total"].sum().reset_index()
        v_dia.columns = ["Fecha", "Ventas (Q)"]
        if not df_gastos.empty:
            g_dia = df_gastos.groupby("fecha")["monto"].sum().reset_index()
            g_dia.columns = ["Fecha", "Gastos (Q)"]
            balance_dia = pd.merge(v_dia, g_dia, on="Fecha", how="outer").fillna(0.0)
        else:
            balance_dia = v_dia.copy()
            balance_dia["Gastos (Q)"] = 0.0
        balance_dia["Diferencia (Q)"] = balance_dia["Ventas (Q)"] - balance_dia["Gastos (Q)"]
        st.dataframe(balance_dia, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("🛠️ Corregir o Eliminar una Venta")
        opciones = {f"ID #{r['id']} | {r['fecha']} | {r['detalle']} ({r['cantidad']}x - Q{r['total']:.0f})": r["id"] for _, r in df_todas.head(50).iterrows()}
        sel_texto = st.selectbox("Selecciona la venta a modificar (últimas 50):", list(opciones.keys()))
        id_sel = opciones[sel_texto]
        filas_filtradas = df_todas.loc[df_todas["id"] == id_sel]
        reg_actual = filas_filtradas.squeeze()

        with st.expander("✏️ Editar cantidad o fecha de esta venta"):
            nueva_cant = st.number_input("Nueva cantidad:", min_value=1, value=int(reg_actual["cantidad"]))
            precio_unit = float(reg_actual["total"]) / int(reg_actual["cantidad"])
            nueva_fecha = st.text_input("Fecha (DD/MM/AAAA):", value=str(reg_actual["fecha"]))
            if st.button("💾 Guardar Cambios", type="primary", use_container_width=True):
                supabase.table("ventas").update({"cantidad": int(nueva_cant), "total": float(precio_unit * nueva_cant), "fecha": nueva_fecha}).eq("id", int(id_sel)).execute()
                st.success("✅ Venta actualizada.")
                st.rerun()

        if st.button("🗑️ Eliminar esta venta permanentemente", type="secondary", use_container_width=True):
            supabase.table("ventas").delete().eq("id", int(id_sel)).execute()
            st.warning("🗑️ Venta eliminada.")
            st.rerun()

    if not df_gastos.empty:
        st.markdown("---")
        st.subheader("🛠️ Historial y Eliminación de Gastos")
        st.dataframe(df_gastos[["id", "fecha", "trabajador", "motivo", "monto"]].head(30), use_container_width=True, hide_index=True)
        opc_g = {f"ID #{r['id']} | {r['fecha']} | {r['motivo']} (-Q{r['monto']:.0f})": r["id"] for _, r in df_gastos.head(50).iterrows()}
        sel_g = st.selectbox("Selecciona el gasto a eliminar (últimos 50):", list(opc_g.keys()))
        if st.button("🗑️ Eliminar este gasto", type="secondary", use_container_width=True):
            supabase.table("gastos").delete().eq("id", int(opc_g[sel_g])).execute()
            st.warning("🗑️ Gasto eliminado.")
            st.rerun()
            
