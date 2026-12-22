import streamlit as st

st.title("¡Hola desde GLUP!")
st.write("Mi primera aplicación en Python ya funciona.")

nombre = st.text_input("Escribe tu nombre:")
if nombre:
    st.success(f"¡Bienvenido, {nombre}!")
  
