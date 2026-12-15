import tkinter as tk
from tkinter import messagebox
from datetime import date
import pymysql
import Conexion
import Componentes
import Tabla

ANCHOS = [95, 230, 120, 220, 130, 100]
ENCABEZADOS = [
    "CI", "NOMBRE COMPLETO", "TELÉFONO", "HOGAR ASIGNADO",
    "FECHA INGRESO", "ESTADO",
]


def _calcular_edad(fecha_nac):
    if not isinstance(fecha_nac, date):
        return "-"
    hoy = date.today()
    edad = hoy.year - fecha_nac.year - ((hoy.month, hoy.day) < (fecha_nac.month, fecha_nac.day))
    return f"{edad} años"


def abrir_ventana_detalle(padre, id_cuidadora):
    try:
        datos = Conexion.consultar(
            "SELECT c.nombres, c.apellidos, c.ci, c.telefono, c.fecha_nacimiento, c.fecha_ingreso, "
            "c.estado, h.numero_hogar, h.nombre_hogar, "
            "COALESCE(d.nombre, '-'), COALESCE(ci.nombre, '-'), COALESCE(z.nombre, '-'), "
            "COALESCE(ca.nombre, '-'), COALESCE(np.numero, '-') "
            "FROM cuidadora c "
            "LEFT JOIN hogar h ON h.id_hogar = c.id_hogar "
            "LEFT JOIN departamentos d ON d.id_departamento = c.id_departamento "
            "LEFT JOIN ciudad ci ON ci.id_ciudad = c.id_ciudad "
            "LEFT JOIN zona z ON z.id_zona = c.id_zona "
            "LEFT JOIN calles ca ON ca.id_calle = c.id_calle "
            "LEFT JOIN numero_puerta np ON np.id_puerta = c.id_puerta "
            "WHERE c.id_cuidadora = %s",
            (id_cuidadora,),
        )
        if not datos:
            messagebox.showerror("Error", "No se encontró la cuidadora seleccionada.", parent=padre)
            return
    except pymysql.MySQLError as error:
        messagebox.showerror("Base de datos", f"No se pudo cargar el detalle:\n{error}", parent=padre)
        return

    (nombres, apellidos, ci, telefono, fnac, fingreso, estado,
     num_hog, nom_hog, dep, ciudad, zona, calle, puerta) = datos[0]

    hogar_txt = "-" if num_hog is None else f"{num_hog} - {nom_hog}"
    estado_txt = "Activo" if str(estado).lower() == "activo" else "Inactivo"
    estado_bg = "#15803D" if estado_txt == "Activo" else "#B91C1C"

    modal = tk.Toplevel(padre)
    modal.title(f"Detalle de {nombres} {apellidos}")
    modal.config(bg="#F8FAFC")
    modal.resizable(False, False)
    Componentes.centrar_ventana(modal, 680, 430)
    modal.transient(padre.winfo_toplevel())
    modal.grab_set()
    modal.bind("<Escape>", lambda e: modal.destroy())

    encabezado = tk.Frame(modal, bg=Componentes.COLOR_MENU)
    encabezado.pack(fill="x")
    tk.Label(
        encabezado,
        text=f"CUIDADORA: {nombres.upper()} {apellidos.upper()}",
        font=(Componentes.FUENTE, 13, "bold"),
        bg=Componentes.COLOR_MENU,
        fg="White",
        pady=12,
        padx=20,
    ).pack(side="left")
    tk.Label(
        encabezado,
        text=estado_txt.upper(),
        font=(Componentes.FUENTE, 10, "bold"),
        bg=estado_bg,
        fg="White",
        padx=12,
        pady=4,
    ).pack(side="right", padx=20)

    cuerpo = tk.Frame(modal, bg="#F8FAFC")
    cuerpo.pack(fill="both", expand=True, padx=20, pady=14)

    secciones = [
        ("INFORMACIÓN PERSONAL", [
            f"CI: {ci}    |    Teléfono: {telefono}",
            f"Fecha de nacimiento: {fnac} ({_calcular_edad(fnac)})",
        ]),
        ("ASIGNACIÓN EN ALDEAS SOS", [
            f"Hogar asignado: {hogar_txt}",
            f"Fecha de ingreso: {fingreso}",
        ]),
        ("DOMICILIO", [
            f"Departamento: {dep}    |    Ciudad: {ciudad}    |    Zona: {zona}",
            f"Calle: {calle}    |    N° de puerta: {puerta}",
        ]),
    ]

    for titulo_sec, lineas in secciones:
        tk.Label(
            cuerpo,
            text=titulo_sec,
            font=(Componentes.FUENTE, 10, "bold"),
            bg="#F8FAFC",
            fg=Componentes.COLOR_BOTON,
        ).pack(anchor="w", pady=(4, 2))
        tarjeta = tk.Frame(
            cuerpo,
            bg=Componentes.COLOR_SECCION,
            highlightbackground=Componentes.COLOR_BORDE_SECCION,
            highlightthickness=1,
        )
        tarjeta.pack(fill="x", pady=(0, 8))
        for idx, linea in enumerate(lineas):
            tk.Label(
                tarjeta,
                text=linea,
                font=(Componentes.FUENTE, 10, "bold" if idx == 0 else "normal"),
                bg=Componentes.COLOR_SECCION,
                fg=Componentes.COLOR_TEXTO,
                anchor="w",
                justify="left",
                wraplength=610,
            ).pack(
                fill="x",
                padx=12,
                pady=(6 if idx == 0 else 2, 6 if idx == len(lineas) - 1 else 2),
            )

    pie = tk.Frame(modal, bg="#F8FAFC")
    pie.pack(fill="x", padx=20, pady=(0, 14))
    btn_cerrar = tk.Button(
        pie,
        text="CERRAR",
        font=(Componentes.FUENTE, 9, "bold"),
        bg=Componentes.COLOR_MENU,
        fg="White",
        activebackground="#2B3B4E",
        activeforeground="White",
        relief="flat",
        cursor="hand2",
        padx=16,
        pady=6,
        command=modal.destroy,
    )
    btn_cerrar.pack(side="right")

    def marcar_inactiva():
        if not messagebox.askyesno(
            "Confirmar cambio",
            f"¿Marcar a {nombres} {apellidos} como INACTIVA?\n\n"
            "Dejará de contarse como cuidadora activa de su hogar.",
            parent=modal,
        ):
            return
        try:
            conex = Conexion.conectar()
        except pymysql.MySQLError as error:
            messagebox.showerror("Base de datos", f"No se pudo conectar:\n{error}", parent=modal)
            return
        try:
            cursor = conex.cursor()
            cursor.execute(
                "UPDATE cuidadora SET estado = 'inactivo' WHERE id_cuidadora = %s",
                (id_cuidadora,),
            )
            conex.commit()
        except pymysql.MySQLError as error:
            conex.rollback()
            messagebox.showerror("Error al actualizar", Conexion.mensaje_error(error), parent=modal)
            return
        finally:
            conex.close()
        modal.destroy()
        messagebox.showinfo("Estado actualizado", f"{nombres} {apellidos} ahora está INACTIVA.", parent=padre)
        mostrar(padre)  # recarga la tabla para ver el cambio

    if estado_txt == "Activo":
        tk.Button(
            pie,
            text="MARCAR COMO INACTIVA",
            font=(Componentes.FUENTE, 9, "bold"),
            bg="#B91C1C",
            fg="White",
            activebackground="#991B1B",
            activeforeground="White",
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=6,
            command=marcar_inactiva,
        ).pack(side="right", padx=(0, 8))


def mostrar(contenedor):
    Componentes.limpiar_contenedor(contenedor)
    Componentes.crear_titulo(contenedor, "RESUMEN DE CUIDADORAS")

    placeholder = "Buscar por nombre, CI o teléfono..."
    entrada_buscar = Componentes.crear_barra_busqueda(contenedor, placeholder)

    def ver_seleccionada(id_cui=None):
        seleccionada = id_cui if id_cui is not None else Tabla.obtener_dato_seleccionado(filas_tabla)
        if seleccionada is None:
            messagebox.showwarning(
                "Selección requerida",
                "Selecciona una cuidadora de la tabla para ver su detalle.",
            )
            return
        abrir_ventana_detalle(contenedor, seleccionada)

    btn_detalle = tk.Button(
        entrada_buscar.master,
        text="VER DETALLE",
        font=(Componentes.FUENTE, 10, "bold"),
        bg=Componentes.COLOR_BOTON,
        fg="White",
        activebackground=Componentes.COLOR_BOTON_HOVER,
        activeforeground="White",
        relief="flat",
        cursor="hand2",
        padx=16,
        pady=7,
        command=ver_seleccionada,
    )
    btn_detalle.pack(side="right", padx=18, pady=10)

    barra_filtros = Componentes.crear_barra_filtros(contenedor)

    try:
        hogares_db = Conexion.consultar(
            "SELECT id_hogar, numero_hogar, nombre_hogar FROM hogar ORDER BY numero_hogar"
        )
        filas = Conexion.consultar(
            "SELECT c.id_cuidadora, c.ci, c.nombres, c.apellidos, c.telefono, "
            "h.id_hogar, h.numero_hogar, h.nombre_hogar, c.fecha_ingreso, "
            "c.estado "
            "FROM cuidadora c "
            "LEFT JOIN hogar h ON h.id_hogar = c.id_hogar "
            "ORDER BY c.apellidos, c.nombres"
        )
    except pymysql.MySQLError as error:
        messagebox.showerror("Base de datos", f"No se pudo cargar el resumen:\n{error}")
        hogares_db, filas = [], []

    opciones_hogar = ["Todos"] + [f"{h[1]} - {h[2]}" for h in hogares_db]
    ids_hogar_filtro = [None] + [h[0] for h in hogares_db]
    combo_hogar = Componentes.agregar_filtro_combo(barra_filtros, "HOGAR", opciones_hogar, ancho=22)
    combo_estado = Componentes.agregar_filtro_combo(barra_filtros, "ESTADO", ["Todos", "Activo", "Inactivo"], ancho=12)

    registros = []
    for fila in filas:
        id_cui, ci, noms, apes, tel, id_hog, num_hog, nom_hog, fingreso, est_cod = fila
        nombre_completo = f"{noms} {apes}"
        hogar = "-" if num_hog is None else f"{num_hog} - {nom_hog}"
        estado = "Activo" if str(est_cod).lower() == "activo" else "Inactivo"
        registros.append({
            "id": id_cui,
            "valores": [ci, nombre_completo, tel, hogar, fingreso, estado],
            "busqueda": f"{ci} {nombre_completo} {tel}".lower(),
            "id_hogar": id_hog,
            "estado": estado,
        })

    def dibujar(evento=None):
        Tabla.vaciar_tabla(filas_tabla)
        buscado = Componentes.obtener_texto_entrada(entrada_buscar).lower()
        filtro_hog = ids_hogar_filtro[combo_hogar.current()] if combo_hogar.current() >= 0 else None
        filtro_est = combo_estado.get()

        mostrados = 0
        for reg in registros:
            if buscado and buscado not in reg["busqueda"]:
                continue
            if filtro_hog is not None and reg["id_hogar"] != filtro_hog:
                continue
            if filtro_est != "Todos" and reg["estado"] != filtro_est:
                continue
            Tabla.agregar_fila(filas_tabla, reg["valores"], ANCHOS, dato=reg["id"])
            mostrados += 1
        lbl_conteo.config(text=f"Mostrando {mostrados} de {len(registros)} (doble clic para detalle)")

    def limpiar_filtros():
        Componentes.agregar_placeholder(entrada_buscar, placeholder)
        combo_hogar.current(0)
        combo_estado.current(0)
        dibujar()

    btn_limpiar = tk.Button(
        barra_filtros,
        text="LIMPIAR FILTROS",
        font=(Componentes.FUENTE, 9, "bold"),
        bg=Componentes.COLOR_MENU,
        fg="White",
        activebackground="#2B3B4E",
        activeforeground="White",
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=6,
        command=limpiar_filtros,
    )
    btn_limpiar.pack(side="right", padx=(6, 12), pady=8)

    lbl_conteo = tk.Label(
        barra_filtros,
        text="",
        font=(Componentes.FUENTE, 9, "bold"),
        bg=Componentes.COLOR_SECCION,
        fg=Componentes.COLOR_MENU,
    )
    lbl_conteo.pack(side="left", padx=12)

    filas_tabla = Tabla.crear_tabla(
        contenedor,
        ENCABEZADOS,
        ANCHOS,
        seleccionable=True,
        al_doble_clic=ver_seleccionada,
    )

    combo_hogar.bind("<<ComboboxSelected>>", dibujar)
    combo_estado.bind("<<ComboboxSelected>>", dibujar)
    entrada_buscar.bind("<KeyRelease>", dibujar)
    dibujar()
