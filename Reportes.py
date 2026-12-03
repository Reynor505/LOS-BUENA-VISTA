import csv
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import pymysql
import Conexion
import Componentes


def _obtener_datos_reporte(tipo, pasos_markov=5):
    """Obtiene encabezados, filas y nombre base para exportar reportes en CSV."""
    tipo_norm = (tipo or "").strip().lower()

    if tipo_norm == "matematicas":
        import Matematicas

        est = Matematicas.obtener_estadisticas_bd(pasos_markov)
        encabezados = ["SECCION", "CONCEPTO", "VALORES / DETALLE"]
        filas = [
            ["RESUMEN", "Participantes activos", est.get("activos", est["ocu_total"])],
            ["RESUMEN", "Hogares activos", est.get("hogares_activos", len(est["hogares"]))],
            ["RESUMEN", "Egresos registrados", est.get("egresos", 0)],
            ["RESUMEN", "Total cupos (1^T * C)", est["cap_total"]],
            ["RESUMEN", "Ocupados totales", est["ocu_total"]],
            ["RESUMEN", "Cupos libres (D)", est["disp_total"]],
            ["RESUMEN", "Porcentaje ocupacion (%)", f"{est['porc_ocupacion']:.2f}%"],
            ["RESUMEN", "Porcentaje disponible (%)", f"{est['porc_disponible']:.2f}%"],
        ]

        for idx, (num, nom, cap, ocu, disp) in enumerate(est["hogares"]):
            fila_m1 = est["m1"][idx] if idx < len(est["m1"]) else [0, 0, 0]
            filas.append([
                "MATRIZ M1 (EDADES)",
                f"{num} - {nom}",
                f"0-5: {fila_m1[0]} | 6-11: {fila_m1[1]} | 12-17: {fila_m1[2]} | Total: {sum(fila_m1)}",
            ])
        tr = est["totales_rango"]
        filas.append([
            "MATRIZ M1 (EDADES)",
            "TOTAL (1^T * M1)",
            f"0-5: {tr[0]} | 6-11: {tr[1]} | 12-17: {tr[2]} | Total: {sum(tr)}",
        ])

        for num, nom, cap, ocu, disp in est["hogares"]:
            pct = (ocu / cap * 100.0) if cap > 0 else 0.0
            filas.append([
                "MATRIZ C (CUPOS)",
                f"{num} - {nom}",
                f"Capacidad: {cap} | Ocupados: {ocu} | Libres (D): {disp} | Ocupacion: {pct:.1f}%",
            ])

        estados = est["markov_estados"]
        for i, estado in enumerate(estados):
            probs = " | ".join(f"{estados[j]}: {est['markov_T'][i][j]:.4f}" for j in range(len(estados)))
            filas.append(["MARKOV T", estado, probs])

        for i, estado in enumerate(estados):
            filas.append([
                f"MARKOV PROYECCION (k={est['markov_k']})",
                estado,
                f"Hoy (conteo): {est['markov_conteo_v0'][i]} | v0: {est['markov_v0'][i]:.4f} | "
                f"Proyeccion t{est['markov_k']}: {est['markov_proyeccion'][i]:.2f} | vk: {est['markov_vk'][i]:.4f}",
            ])

        for i, fila_n in enumerate(est["markov_N"]):
            valores_n = " | ".join(f"{estados[j]}: {fila_n[j]:.4f}" for j in range(len(fila_n)))
            filas.append([
                "MARKOV N (FUNDAMENTAL)",
                estados[i],
                f"{valores_n} | Tiempo esperado: {est['markov_t_esperado'][i]:.2f}",
            ])

        return encabezados, filas, "reporte_matematicas"

    if tipo_norm == "accesos":
        encabezados = ["ID REGISTRO", "NOMBRE COMPLETO", "USUARIO", "ROL", "FECHA Y HORA", "RESULTADO"]
        filas = []
        try:
            accesos = Conexion.consultar(
                "SELECT r.id_registro, CONCAT(u.nombre, ' ', u.apellido), u.nombre_usuario, "
                "rol.nombre, r.fecha_hora, UPPER(r.resultado) "
                "FROM registro_acceso r "
                "JOIN usuario u ON u.id_usuario = r.id_usuario "
                "JOIN rol ON rol.id_rol = u.id_rol "
                "ORDER BY r.fecha_hora DESC, r.id_registro DESC"
            )
            for id_reg, nombre_comp, usuario, rol, fhora, resultado in accesos:
                fecha_txt = fhora.strftime("%Y-%m-%d %H:%M:%S") if hasattr(fhora, "strftime") else str(fhora)
                filas.append([id_reg, nombre_comp, usuario, rol, fecha_txt, resultado])
        except pymysql.MySQLError:
            pass
        return encabezados, filas, "reporte_accesos"

    if tipo_norm == "hogares":
        encabezados = ["NUMERO", "NOMBRE HOGAR", "CAPACIDAD", "OCUPADOS", "DISPONIBLES", "ESTADO"]
        filas = []
        try:
            datos = Conexion.consultar(
                "SELECT h.numero_hogar, h.nombre_hogar, h.capacidad, "
                "(SELECT COUNT(*) FROM asignacion_hogar a WHERE a.id_hogar = h.id_hogar AND a.fecha_fin IS NULL), "
                "h.estado "
                "FROM hogar h ORDER BY h.numero_hogar"
            )
            for num, nom, cap, ocu, estado in datos:
                disp = max(0, int(cap) - int(ocu))
                filas.append([num, nom, cap, ocu, disp, estado])
        except pymysql.MySQLError:
            pass
        return encabezados, filas, "reporte_hogares"

    if tipo_norm == "participantes":
        encabezados = ["CI", "NOMBRE COMPLETO", "FECHA NACIMIENTO", "SEXO", "INGRESO", "ESTADO"]
        filas = []
        try:
            datos = Conexion.consultar(
                "SELECT p.ci, CONCAT(p.nombre, ' ', p.apellido), p.fecha_de_nacimiento, p.sexo, "
                "p.fecha_de_ingreso, CASE WHEN e.id_egreso IS NULL THEN 'Activo' ELSE 'Egresado' END "
                "FROM participantes p "
                "LEFT JOIN egreso e ON e.id_participante = p.id_participante "
                "ORDER BY p.apellido, p.nombre"
            )
            for row in datos:
                filas.append(list(row))
        except pymysql.MySQLError:
            pass
        return encabezados, filas, "reporte_participantes"

    raise ValueError(f"Tipo de reporte no reconocido: {tipo}")


def exportar_csv(datos, filas=None, nombre_base="reporte", padre=None):
    """Exporta encabezados y filas (o una tupla (encabezados, filas, nombre_base)) a CSV."""
    if filas is None and isinstance(datos, (tuple, list)) and len(datos) >= 2:
        encabezados = list(datos[0])
        filas_exportar = list(datos[1])
        if len(datos) >= 3 and datos[2]:
            nombre_base = str(datos[2])
    else:
        encabezados = list(datos)
        filas_exportar = list(filas or [])

    if not filas_exportar:
        messagebox.showinfo("Sin registros", "No existen datos para exportar.", parent=padre)
        return None

    nombre_defecto = f"{nombre_base}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    ruta = filedialog.asksaveasfilename(
        parent=padre,
        title="Guardar reporte CSV",
        initialfile=nombre_defecto,
        defaultextension=".csv",
        filetypes=[("Archivo CSV", "*.csv"), ("Todos los archivos", "*.*")],
    )
    if not ruta:
        return None

    try:
        with open(ruta, "w", encoding="utf-8-sig", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(encabezados)
            for fila in filas_exportar:
                escritor.writerow(fila)
    except OSError as error:
        messagebox.showerror("Error al exportar", f"No se pudo guardar el archivo CSV:\n{error}", parent=padre)
        return None

    messagebox.showinfo(
        "Exportación exitosa",
        f"Se exportaron {len(filas_exportar)} registros en:\n{ruta}",
        parent=padre,
    )
    return ruta


def abrir_centro_reportes(contenedor):
    """Abre una ventana modal para exportar los distintos reportes del sistema."""
    modal = tk.Toplevel(contenedor)
    modal.title("Centro de Reportes - Aldeas SOS")
    modal.config(bg="#F8FAFC")
    modal.resizable(False, False)
    Componentes.centrar_ventana(modal, 460, 340)
    modal.transient(contenedor.winfo_toplevel())
    modal.grab_set()

    tk.Label(
        modal,
        text="CENTRO DE REPORTES",
        font=(Componentes.FUENTE, 14, "bold"),
        bg=Componentes.COLOR_MENU,
        fg="White",
        pady=12,
    ).pack(fill="x")

    cuerpo = tk.Frame(modal, bg="#F8FAFC")
    cuerpo.pack(fill="both", expand=True, padx=24, pady=18)

    tk.Label(
        cuerpo,
        text="Selecciona el reporte que deseas exportar en formato CSV:",
        font=(Componentes.FUENTE, 10),
        bg="#F8FAFC",
        fg=Componentes.COLOR_TEXTO,
    ).pack(anchor="w", pady=(0, 12))

    opciones = [
        ("REPORTE MATEMÁTICO (CSV)", "matematicas"),
        ("REPORTE DE HOGARES (CSV)", "hogares"),
        ("REPORTE DE PARTICIPANTES (CSV)", "participantes"),
        ("REPORTE DE ACCESOS (CSV)", "accesos"),
    ]

    for texto, clave in opciones:
        btn = tk.Button(
            cuerpo,
            text=texto,
            font=(Componentes.FUENTE, 10, "bold"),
            bg=Componentes.COLOR_BOTON,
            fg="White",
            activebackground=Componentes.COLOR_BOTON_HOVER,
            activeforeground="White",
            relief="flat",
            cursor="hand2",
            pady=9,
            command=lambda c=clave: exportar_csv(_obtener_datos_reporte(c), padre=modal),
        )
        btn.pack(fill="x", pady=5)
