"""Interfaz Streamlit del detector de fraude (RF09).

Ejecutar desde la raíz del proyecto:
    streamlit run fraude/interfaz/app.py

Cinco pestañas: Resumen, Alertas, Benford, Métricas y Bitácora. Cada una trae un
cuadro desplegable que explica para qué sirve.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Permite ejecutar la app desde cualquier carpeta: se agrega la raíz del proyecto a la ruta de importación.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from fraude.alertas.gestor import TRANSICIONES  # noqa: E402
from fraude.datos import cargador  # noqa: E402
from fraude.excepciones import ErrorFraude, TransicionInvalidaError  # noqa: E402
from fraude.flujo import ejecutar  # noqa: E402
from fraude.metricas import evaluacion  # noqa: E402
from fraude.modelos.alerta import EstadoAlerta  # noqa: E402

st.set_page_config(page_title="Detector de fraude", layout="wide")
st.title("Auditoría y detección de fraude")
st.caption("Tarjetas y transferencias")

# ---------- Barra lateral: de dónde salen los datos ----------
with st.sidebar:
    st.header("Datos")
    archivos = sorted(p.name for p in Path("ejemplos").iterdir() if p.suffix in cargador.FORMATOS)
    elegido = st.selectbox("Archivo de operaciones", archivos)
    if st.button("Ejecutar análisis", type="primary"):
        try:
            st.session_state["r"] = ejecutar(cargador.leer(f"ejemplos/{elegido}"))
        except (ErrorFraude, ValueError) as error:
            st.error(f"No se pudo analizar el archivo: {error}")
    st.text_input("Analista", "analista1", key="analista")
    if "r" in st.session_state and st.button("Guardar resultado"):
        cargador.guardar(st.session_state["r"].operaciones, "data/operaciones_evaluadas.parquet")
        st.success("Guardado en data/operaciones_evaluadas.parquet")

# El resultado se guarda en la sesión para que sobreviva a cada interacción con la pantalla.
r = st.session_state.get("r")
if r is None:
    st.info("Pulsa «Ejecutar análisis» en la barra lateral para evaluar las operaciones del archivo elegido.")
    st.stop()

ops = r.operaciones
t_res, t_alertas, t_benford, t_metricas, t_bitacora = st.tabs(
    ["Resumen", "Alertas", "Benford", "Métricas", "Bitácora"])

# ---------- Resumen ----------
with t_res:
    with st.expander("¿Qué es esto y para qué sirve?"):
        st.markdown("""
**Resumen: la vista rápida de lo que pasó.** No se hace nada aquí; sirve para mirar el panorama.
- Las tarjetas muestran cuántas operaciones se analizaron, cuántas alertas salieron y cuántas son de nivel alto.
- *Operaciones por nivel de riesgo*: casi todas son «bajo»; las pocas «medio» y «alto» son las sospechosas.
- *Reglas más activadas*: cuántas veces se cumplió cada regla (R01 a R06).""")
    c = st.columns(4)
    c[0].metric("Operaciones", f"{len(ops):,}")
    c[1].metric("Alertas", len(r.gestor.alertas))
    c[2].metric("Nivel alto", int((ops["nivel"] == "alto").sum()))
    c[3].metric("Monto total (S/)", f"{ops['monto'].sum():,.0f}")
    st.subheader("Operaciones por nivel de riesgo")
    st.bar_chart(ops["nivel"].value_counts().reindex(["bajo", "medio", "alto"]))
    st.subheader("Reglas más activadas")
    st.bar_chart(ops[r.motor.codigos].sum())

# ---------- Alertas: el trabajo del analista ----------
with t_alertas:
    with st.expander("¿Qué es esto y para qué sirve?"):
        st.markdown("""
**Alertas: lo que una persona debe revisar.** Cada alerta es una operación sospechosa.
1. Filtra la tabla por nivel o por estado.
2. Elige una alerta en *Revisar alerta*: verás los datos de la operación y **qué reglas la activaron y cuántos puntos aportó cada una**.
3. Decide y cambia el estado: `nueva` → `en_revision` → `escalada`, `falso_positivo` o `fraude_confirmado` (estos dos últimos cierran la alerta).

Cada cambio queda registrado en la pestaña Bitácora.""")
    alertas = list(r.gestor.alertas.values())
    f1, f2 = st.columns(2)
    niveles = f1.multiselect("Nivel", ["medio", "alto"], ["medio", "alto"])
    estados = f2.multiselect("Estado", [e.value for e in EstadoAlerta], [e.value for e in EstadoAlerta])
    visibles = [a for a in alertas if a.nivel in niveles and a.estado.value in estados]
    tabla = pd.DataFrame([{
        "alerta": a.id_alerta, "operación": a.id_operacion, "puntaje": a.puntaje, "nivel": a.nivel,
        "reglas": ", ".join(d.codigo for d in a.reglas_cumplidas), "estado": a.estado.value,
    } for a in visibles])
    st.dataframe(tabla, hide_index=True)
    if visibles:
        elegida = st.selectbox("Revisar alerta", [a.id_alerta for a in visibles])
        alerta = r.gestor.alertas[elegida]
        fila = ops[ops["id_operacion"] == alerta.id_operacion].iloc[0]
        st.write(f"**{fila['tipo_operacion'].capitalize()}** de S/ {fila['monto']:,.2f} en {fila['ciudad']} "
                 f"({fila['fecha_hora']:%d/%m/%Y %H:%M}) · cliente {fila['id_cliente']}")
        st.table(pd.DataFrame([{"regla": d.codigo, "puntos": d.puntos} for d in alerta.reglas_cumplidas]))
        permitidos = sorted(e.value for e in TRANSICIONES[alerta.estado])
        if permitidos:
            nuevo = st.selectbox("Nuevo estado", permitidos)
            motivo = st.text_input("Motivo del cambio")
            if st.button("Aplicar cambio"):
                try:
                    r.gestor.cambiar_estado(elegida, EstadoAlerta(nuevo), st.session_state["analista"], motivo)
                    st.rerun()
                except TransicionInvalidaError as error:
                    st.error(str(error))
        else:
            st.success("Alerta cerrada.")
    st.caption("Últimos eventos: " + " · ".join(r.interfaz.eventos[-3:]))

# ---------- Benford ----------
with t_benford:
    with st.expander("¿Qué es esto y para qué sirve?"):
        st.markdown("""
**Benford: ¿los montos parecen reales o inventados?** Es una prueba aparte de las reglas y mira todos los montos juntos.
En datos reales, el primer dígito no se reparte parejo: el 1 aparece cerca del 30 % y el 9 menos del 5 %.
- **Esperado**: lo que dice la teoría de Benford.
- **Observado**: lo que hay realmente en tus montos.
- Si las dos líneas se parecen, los datos son naturales; si se separan mucho, podrían estar manipulados.
- **MAD**: distancia promedio entre ambas líneas (más baja es mejor). **χ²**: otra forma de medir lo mismo.

Con datos sintéticos suele salir «no conforme», porque los montos de ejemplo giran alrededor de un valor fijo.""")
    b = r.benford
    st.write(f"Conformidad: **{b['conformidad']}** · MAD {b['mad']:.4f} · χ² {b['chi2']:.1f} "
             f"({'rechaza' if b['rechaza_h0'] else 'no rechaza'} Benford al 5 %)")
    st.line_chart(b["tabla"].set_index("digito")[["observado", "esperado"]])

# ---------- Métricas ----------
with t_metricas:
    with st.expander("¿Qué es esto y para qué sirve?"):
        st.markdown("""
**Métricas: ¿qué tan bueno es el detector?** Se puede medir porque los datos sintéticos traen la respuesta (`es_fraude`).
- **Precisión**: de lo que el sistema marcó, cuánto era fraude de verdad (pocas falsas alarmas).
- **Recall**: de todos los fraudes reales, cuántos encontró.
- **F1**: un número que combina los dos.
- **Umbral**: si lo bajas, detecta más fraudes pero también más falsas alarmas.
- La tabla final muestra qué tipos de fraude se detectan mejor.""")
    umbral = st.slider("Umbral de puntaje", 10, 100, r.motor.niveles["medio"], 5)
    m = evaluacion.evaluar(ops, umbral)
    c = st.columns(3)
    c[0].metric("Precisión", f"{m['precision']:.2f}")
    c[1].metric("Recall", f"{m['recall']:.2f}")
    c[2].metric("F1", f"{m['f1']:.2f}")
    st.write("Matriz de confusión")
    st.table(pd.DataFrame([[m["vp"], m["fn"]], [m["fp"], m["vn"]]],
                          index=["Fraude real", "Normal real"], columns=["Detectada", "No detectada"]))
    st.write("Detección por tipo de fraude")
    st.dataframe(evaluacion.por_tipo_fraude(ops, umbral), hide_index=True)

# ---------- Bitácora ----------
with t_bitacora:
    with st.expander("¿Qué es esto y para qué sirve?"):
        st.markdown("""
**Bitácora: el registro de auditoría.** Guarda cada alerta creada y cada cambio de estado, con fecha y usuario.
Los registros están enlazados con hashes: si alguien edita o borra uno, el mensaje verde pasa a rojo.
Sirve para demostrar que las decisiones sobre las alertas no se pueden alterar sin que se note.""")
    ok = r.bitacora.verificar()
    (st.success if ok else st.error)("Cadena de hashes íntegra" if ok else "¡La bitácora fue alterada!")
    st.dataframe(pd.DataFrame(r.bitacora.leer()).drop(columns=["hash_anterior"], errors="ignore").tail(200),
                 hide_index=True)
