import calendar
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from datetime import date, datetime, timedelta
import pymysql
import Conexion

COLOR_FONDO = "#FFFFFF"
COLOR_MENU = "#1F2B3A"
COLOR_SECCION = "#D6EBFF"
COLOR_BORDE_SECCION = "#A5D3FB"
COLOR_BORDE_CAMPO = "#CBD5E1"
COLOR_TEXTO = "#1E293B"
COLOR_BOTON = "#004AAD"
COLOR_BOTON_HOVER = "#003A8A"
MARCADOR_FECHA = "AAAA-MM-DD"
MAX_CUIDADORAS = 3
FUENTE = "Segoe UI"
MESES_ES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]
DIAS_ES = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sá", "Do"]


def centrar_ventana(ventana, ancho, alto):
    ventana.update_idletasks()
    x = max(0, (ventana.winfo_screenwidth() - ancho) // 2)
    y = max(0, (ventana.winfo_screenheight() - alto) // 2)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def maximizar_ventana(ventana):
    ventana.update_idletasks()
    try:
        ventana.state("zoomed")
    except tk.TclError:
        ancho = ventana.winfo_screenwidth()
        alto = ventana.winfo_screenheight()
        ventana.geometry(f"{ancho}x{alto}+0+0")


def limpiar_contenedor(contenedor):
    for widget in contenedor.winfo_children():
        widget.destroy()


def crear_titulo(padre, texto):
    tk.Label(padre, text=texto, font=(FUENTE, 20, "bold"),
             bg=COLOR_FONDO, fg=COLOR_MENU).pack(anchor="w", padx=20, pady=(16, 8))


def crear_marco(padre):
    marco = tk.Frame(padre, bg=COLOR_SECCION, highlightbackground=COLOR_BORDE_SECCION, highlightthickness=1)
    marco.pack(fill="x", padx=20, pady=(0, 6))
    marco.grid_columnconfigure(0, weight=1, uniform="col")
    marco.grid_columnconfigure(1, weight=1, uniform="col")
    return marco


def crear_seccion(padre, texto):
    tk.Label(padre, text=texto, font=(FUENTE, 13, "bold"),
             bg=COLOR_FONDO, fg=COLOR_BOTON).pack(anchor="w", padx=20, pady=(12, 4))
    return crear_marco(padre)


def crear_campo(marco, texto, fila, columna):
    tk.Label(marco, text=texto, font=(FUENTE, 10, "bold"),
             bg=COLOR_SECCION, fg=COLOR_TEXTO).grid(row=fila * 2, column=columna, sticky="w", padx=15, pady=(8, 2))
    entrada = tk.Entry(marco, font=(FUENTE, 11), relief="flat", bg="#FFFFFF", fg=COLOR_TEXTO,
                       highlightthickness=1, highlightbackground=COLOR_BORDE_CAMPO, highlightcolor=COLOR_BOTON)
    entrada.grid(row=fila * 2 + 1, column=columna, sticky="ew", padx=15, pady=(0, 8), ipady=5)
    return entrada


def crear_combo(marco, texto, fila, columna, valores):
    estilo = ttk.Style()
    estilo.configure("TCombobox", padding=4)
    tk.Label(marco, text=texto, font=(FUENTE, 10, "bold"),
             bg=COLOR_SECCION, fg=COLOR_TEXTO).grid(row=fila * 2, column=columna, sticky="w", padx=15, pady=(8, 2))
    combo = ttk.Combobox(marco, values=valores, state="readonly", font=(FUENTE, 11))
    combo.grid(row=fila * 2 + 1, column=columna, sticky="ew", padx=15, pady=(0, 8), ipady=3)
    return combo


def _escribir_entrada_fecha(entrada, texto, color):
    if getattr(entrada, "_solo_lectura", False):
        entrada.config(state="normal")
    entrada.delete(0, "end")
    entrada.insert(0, texto)
    entrada.config(fg=color, readonlybackground="#FFFFFF")
    if getattr(entrada, "_solo_lectura", False):
        entrada.config(state="readonly")


def abrir_calendario(widget_ancla, entrada):
    padre_top = widget_ancla.winfo_toplevel()
    prev_grab = padre_top.grab_current()

    fecha_sel = validar_fecha(entrada.get())
    hoy = date.today()
    fecha_ref = fecha_sel if fecha_sel is not None else hoy
    estado = {"anio": fecha_ref.year, "mes": fecha_ref.month}

    popup = tk.Toplevel(padre_top)
    popup.title("Seleccionar fecha")
    popup.config(bg="#FFFFFF", highlightbackground=COLOR_MENU, highlightthickness=1)
    popup.resizable(False, False)
    popup.transient(padre_top)

    def cerrar():
        try:
            popup.grab_release()
        except tk.TclError:
            pass
        popup.destroy()
        if prev_grab is not None and prev_grab.winfo_exists() and prev_grab != popup:
            prev_grab.grab_set()

    popup.protocol("WM_DELETE_WINDOW", cerrar)
    popup.bind("<Escape>", lambda e: cerrar())

    def seleccionar_fecha(fecha):
        _escribir_entrada_fecha(entrada, fecha.strftime("%Y-%m-%d"), COLOR_TEXTO)
        cerrar()

    cabecera = tk.Frame(popup, bg=COLOR_MENU)
    cabecera.pack(fill="x")

    btn_prev = tk.Button(
        cabecera, text="◀", font=(FUENTE, 9, "bold"), bg=COLOR_MENU, fg="White",
        activebackground="#2B3B4E", activeforeground="White", relief="flat",
        cursor="hand2", padx=8, pady=6,
    )
    btn_prev.pack(side="left", padx=(6, 2), pady=6)

    combo_mes = ttk.Combobox(cabecera, values=MESES_ES, state="readonly", font=(FUENTE, 9, "bold"), width=11)
    combo_mes.pack(side="left", padx=2, pady=6)

    anio_min = min(1930, fecha_ref.year)
    anio_max = max(hoy.year + 5, fecha_ref.year)
    anios_lista = [str(y) for y in range(anio_max, anio_min - 1, -1)]
    combo_anio = ttk.Combobox(cabecera, values=anios_lista, state="readonly", font=(FUENTE, 9, "bold"), width=5)
    combo_anio.pack(side="left", padx=2, pady=6)

    btn_next = tk.Button(
        cabecera, text="▶", font=(FUENTE, 9, "bold"), bg=COLOR_MENU, fg="White",
        activebackground="#2B3B4E", activeforeground="White", relief="flat",
        cursor="hand2", padx=8, pady=6,
    )
    btn_next.pack(side="right", padx=(2, 6), pady=6)

    fila_dias = tk.Frame(popup, bg=COLOR_SECCION)
    fila_dias.pack(fill="x")
    for col, dia_txt in enumerate(DIAS_ES):
        fila_dias.grid_columnconfigure(col, weight=1, uniform="cal_col")
        tk.Label(
            fila_dias, text=dia_txt, font=(FUENTE, 9, "bold"),
            bg=COLOR_SECCION, fg=COLOR_MENU, pady=5,
        ).grid(row=0, column=col, sticky="nsew")

    cuadricula = tk.Frame(popup, bg="#FFFFFF", padx=6, pady=6)
    cuadricula.pack(fill="both", expand=True)
    botones_dias = []
    for fila in range(6):
        fila_botones = []
        for col in range(7):
            cuadricula.grid_columnconfigure(col, weight=1, uniform="cal_btn")
            btn = tk.Button(
                cuadricula, text="", font=(FUENTE, 9), relief="flat", cursor="hand2",
                width=4, pady=4, bd=0,
            )
            btn.grid(row=fila, column=col, padx=1, pady=1, sticky="nsew")
            fila_botones.append(btn)
        botones_dias.append(fila_botones)

    def renderizar():
        anio, mes = estado["anio"], estado["mes"]
        combo_mes.current(mes - 1)
        combo_anio.set(str(anio))

        semanas = calendar.Calendar(firstweekday=0).monthdatescalendar(anio, mes)
        while len(semanas) < 6:
            ultimo = semanas[-1][-1]
            semanas.append([ultimo + timedelta(days=i) for i in range(1, 8)])

        for f_idx, semana in enumerate(semanas[:6]):
            for c_idx, dia_fecha in enumerate(semana):
                btn = botones_dias[f_idx][c_idx]
                es_mes = (dia_fecha.month == mes)
                es_sel = (fecha_sel is not None and dia_fecha == fecha_sel)
                es_hoy = (dia_fecha == hoy)

                if es_sel:
                    bg, fg, fuente = COLOR_BOTON, "White", (FUENTE, 9, "bold")
                    hover_bg = COLOR_BOTON_HOVER
                elif es_hoy:
                    bg, fg, fuente = "#E0F2FE", COLOR_BOTON, (FUENTE, 9, "bold")
                    hover_bg = "#BAE6FD"
                elif es_mes:
                    bg, fg, fuente = "#FFFFFF", COLOR_TEXTO, (FUENTE, 9)
                    hover_bg = "#DBEAFE"
                else:
                    bg, fg, fuente = "#F8FAFC", "#94A3B8", (FUENTE, 9)
                    hover_bg = "#E2E8F0"

                btn.config(
                    text=str(dia_fecha.day),
                    bg=bg,
                    fg=fg,
                    font=fuente,
                    activebackground=hover_bg,
                    activeforeground=fg,
                    command=lambda f=dia_fecha: seleccionar_fecha(f),
                )
                btn.bind("<Enter>", lambda e, b=btn, hb=hover_bg: b.config(bg=hb))
                btn.bind("<Leave>", lambda e, b=btn, bb=bg: b.config(bg=bb))

    def cambiar_mes(delta):
        nuevo_mes = estado["mes"] + delta
        nuevo_anio = estado["anio"]
        if nuevo_mes < 1:
            nuevo_mes = 12
            nuevo_anio = max(anio_min, nuevo_anio - 1)
        elif nuevo_mes > 12:
            nuevo_mes = 1
            nuevo_anio = min(anio_max, nuevo_anio + 1)
        estado["anio"] = nuevo_anio
        estado["mes"] = nuevo_mes
        renderizar()

    def al_elegir_combo(evento=None):
        estado["mes"] = combo_mes.current() + 1
        estado["anio"] = int(combo_anio.get())
        renderizar()

    btn_prev.config(command=lambda: cambiar_mes(-1))
    btn_next.config(command=lambda: cambiar_mes(1))
    combo_mes.bind("<<ComboboxSelected>>", al_elegir_combo)
    combo_anio.bind("<<ComboboxSelected>>", al_elegir_combo)

    pie = tk.Frame(popup, bg="#F8FAFC", highlightbackground=COLOR_BORDE_CAMPO, highlightthickness=1)
    pie.pack(fill="x")
    tk.Button(
        pie, text="HOY", font=(FUENTE, 9, "bold"), bg=COLOR_BOTON, fg="White",
        activebackground=COLOR_BOTON_HOVER, activeforeground="White",
        relief="flat", cursor="hand2", padx=12, pady=4,
        command=lambda: seleccionar_fecha(hoy),
    ).pack(side="left", padx=8, pady=6)
    tk.Button(
        pie, text="CERRAR", font=(FUENTE, 9, "bold"), bg="#E2E8F0", fg=COLOR_MENU,
        activebackground="#CBD5E1", activeforeground=COLOR_MENU,
        relief="flat", cursor="hand2", padx=12, pady=4,
        command=cerrar,
    ).pack(side="right", padx=8, pady=6)

    renderizar()
    popup.update_idletasks()
    ancho_p = popup.winfo_reqwidth()
    alto_p = popup.winfo_reqheight()
    x = widget_ancla.winfo_rootx()
    y = widget_ancla.winfo_rooty() + widget_ancla.winfo_height() + 2
    if x + ancho_p > popup.winfo_screenwidth():
        x = max(0, popup.winfo_screenwidth() - ancho_p - 8)
    if y + alto_p > popup.winfo_screenheight():
        y = max(0, widget_ancla.winfo_rooty() - alto_p - 2)
    popup.geometry(f"+{x}+{y}")
    popup.grab_set()
    popup.focus_set()


def crear_selector_fecha(marco, fila, columna, padx=15, pady=(0, 8), ipady=5, fuente_tam=11):
    contenedor = tk.Frame(
        marco,
        bg="#FFFFFF",
        highlightthickness=1,
        highlightbackground=COLOR_BORDE_CAMPO,
        highlightcolor=COLOR_BOTON,
    )
    contenedor.grid(row=fila, column=columna, sticky="ew", padx=padx, pady=pady)
    contenedor.grid_columnconfigure(0, weight=1)

    entrada = tk.Entry(
        contenedor,
        font=(FUENTE, fuente_tam),
        relief="flat",
        bd=0,
        bg="#FFFFFF",
        readonlybackground="#FFFFFF",
        fg=COLOR_TEXTO,
        cursor="hand2",
    )
    entrada._solo_lectura = True
    entrada.grid(row=0, column=0, sticky="ew", padx=(8, 4), ipady=ipady)

    btn_cal = tk.Button(
        contenedor,
        text="📅",
        font=(FUENTE, max(9, fuente_tam - 1)),
        bg=COLOR_BOTON,
        fg="White",
        activebackground=COLOR_BOTON_HOVER,
        activeforeground="White",
        relief="flat",
        cursor="hand2",
        padx=8,
        pady=max(1, ipady - 3),
    )
    btn_cal.grid(row=0, column=1, sticky="ns")
    btn_cal.bind("<Enter>", lambda e: btn_cal.config(bg=COLOR_BOTON_HOVER))
    btn_cal.bind("<Leave>", lambda e: btn_cal.config(bg=COLOR_BOTON))

    def abrir(evento=None):
        abrir_calendario(contenedor, entrada)
        return "break"

    btn_cal.config(command=abrir)
    entrada.bind("<Button-1>", abrir)
    entrada.bind("<space>", abrir)
    entrada.bind("<Return>", abrir)

    reiniciar_fecha(entrada)
    return entrada


def crear_campo_fecha(marco, texto, fila, columna):
    tk.Label(marco, text=texto, font=(FUENTE, 10, "bold"),
             bg=COLOR_SECCION, fg=COLOR_TEXTO).grid(row=fila * 2, column=columna, sticky="w", padx=15, pady=(8, 2))
    return crear_selector_fecha(marco, fila * 2 + 1, columna)


def reiniciar_fecha(entrada):
    _escribir_entrada_fecha(entrada, MARCADOR_FECHA, "gray")


def establecer_fecha_hoy(entrada):
    _escribir_entrada_fecha(entrada, datetime.now().strftime("%Y-%m-%d"), COLOR_TEXTO)


def validar_fecha(texto):
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None

def crear_boton_registrar(padre, comando_registrar, fijo_abajo=False, comando_limpiar=None):
    marco = tk.Frame(padre, bg=COLOR_FONDO)
    if fijo_abajo:
        marco.pack(side="bottom", fill="x", padx=20, pady=12)
    else:
        marco.pack(fill="x", padx=20, pady=15)
    boton = tk.Button(marco, text="REGISTRAR", font=(FUENTE, 12, "bold"), bg=COLOR_BOTON, fg="White",
                      activebackground=COLOR_BOTON_HOVER, activeforeground="White", relief="flat",
                      cursor="hand2", padx=28, pady=10, command=comando_registrar)
    boton.pack(side="right")
    boton.bind("<Enter>", lambda e: boton.config(bg=COLOR_BOTON_HOVER))
    boton.bind("<Leave>", lambda e: boton.config(bg=COLOR_BOTON))
    if comando_limpiar is not None:
        btn_limpiar = tk.Button(marco, text="LIMPIAR", font=(FUENTE, 11, "bold"), bg="#E2E8F0", fg=COLOR_MENU,
                                activebackground="#CBD5E1", activeforeground=COLOR_MENU, relief="flat",
                                cursor="hand2", padx=18, pady=10, command=comando_limpiar)
        btn_limpiar.pack(side="right", padx=(0, 10))
    return boton


def crear_contenedor_desplazable(padre):
    contenedor_scroll = tk.Frame(padre, bg=COLOR_FONDO)
    contenedor_scroll.pack(fill="both", expand=True)

    lienzo = tk.Canvas(contenedor_scroll, bg=COLOR_FONDO, highlightthickness=0)
    barra = tk.Scrollbar(contenedor_scroll, orient="vertical", command=lienzo.yview)
    lienzo.configure(yscrollcommand=barra.set)

    barra.pack(side="right", fill="y")
    lienzo.pack(side="left", fill="both", expand=True)

    interior = tk.Frame(lienzo, bg=COLOR_FONDO)
    ventana_id = lienzo.create_window((0, 0), window=interior, anchor="nw")

    interior.bind("<Configure>", lambda e: lienzo.configure(scrollregion=lienzo.bbox("all")))
    lienzo.bind("<Configure>", lambda e: lienzo.itemconfigure(ventana_id, width=e.width))

    def rueda(evento):
        if lienzo.winfo_exists() and interior.winfo_reqheight() > lienzo.winfo_height():
            lienzo.yview_scroll(int(-1 * (evento.delta / 120)), "units")

    lienzo.bind("<Enter>", lambda e: lienzo.bind_all("<MouseWheel>", rueda))
    lienzo.bind("<Leave>", lambda e: lienzo.unbind_all("<MouseWheel>"))
    lienzo.bind("<Destroy>", lambda e: lienzo.unbind_all("<MouseWheel>"))
    return interior


def agregar_placeholder(entrada, texto_placeholder):
    entrada._placeholder_texto = texto_placeholder
    entrada._placeholder_activo = True
    entrada.delete(0, "end")
    entrada.insert(0, texto_placeholder)
    entrada.config(fg="#64748B")

    def al_entrar(evento):
        if getattr(entrada, "_placeholder_activo", False):
            entrada.delete(0, "end")
            entrada.config(fg=COLOR_TEXTO)
            entrada._placeholder_activo = False

    def al_salir(evento):
        if entrada.get() == "":
            entrada._placeholder_activo = True
            entrada.insert(0, texto_placeholder)
            entrada.config(fg="#64748B")

    entrada.bind("<FocusIn>", al_entrar)
    entrada.bind("<FocusOut>", al_salir)


def obtener_texto_entrada(entrada):
    if getattr(entrada, "_placeholder_activo", False):
        return ""
    return entrada.get().strip()
 


def crear_barra_busqueda(padre, placeholder=""):
    barra = tk.Frame(padre, bg=COLOR_MENU)
    barra.pack(fill="x", padx=20, pady=(0, 10))
    tk.Label(barra, text="BUSCAR", font=(FUENTE, 11, "bold"), bg=COLOR_MENU,
             fg="White").pack(side="left", padx=(18, 12), pady=12)
    entrada = tk.Entry(barra, font=(FUENTE, 12), relief="flat", width=36, bg="#FFFFFF", fg=COLOR_TEXTO,
                       highlightthickness=1, highlightbackground=COLOR_BORDE_CAMPO, highlightcolor="#7CCFF1")
    entrada.pack(side="left", padx=(0, 14), pady=12, ipady=5)
    if placeholder:
        agregar_placeholder(entrada, placeholder)
    return entrada


def crear_barra_filtros(padre):
    marco = tk.Frame(padre, bg=COLOR_SECCION, highlightbackground=COLOR_BORDE_SECCION, highlightthickness=1)
    marco.pack(fill="x", padx=20, pady=(0, 10))
    return marco


def agregar_filtro_combo(barra_filtros, texto, valores, ancho=18):
    estilo = ttk.Style()
    estilo.configure("TCombobox", padding=3)
    bloque = tk.Frame(barra_filtros, bg=COLOR_SECCION)
    bloque.pack(side="left", padx=(12, 6), pady=8)
    tk.Label(bloque, text=texto, font=(FUENTE, 9, "bold"), bg=COLOR_SECCION, fg=COLOR_TEXTO).pack(anchor="w")
    combo = ttk.Combobox(bloque, values=valores, state="readonly", font=(FUENTE, 10), width=ancho)
    if valores:
        combo.current(0)
    combo.pack(pady=(2, 0))
    return combo


def cargar_hogares():
    ids = []
    nombres = []
    try:
        filas = Conexion.consultar("SELECT id_hogar, numero_hogar, nombre_hogar FROM hogar "
                                   "WHERE estado = 'activo' ORDER BY numero_hogar")
        for fila in filas:
            ids.append(fila[0])
            nombres.append(f"{fila[1]} - {fila[2]}")
    except pymysql.MySQLError as error:
        messagebox.showerror("Base de datos", f"No se pudieron cargar los hogares:\n{error}")
    return ids, nombres

def conectar_direccion(combo_dep, combo_ciudad, combo_zona, combo_calle):
    ids_dep = []
    ids_ciudad = []
    ids_zona = []
    ids_calle = []

    def llenar(combo, lista_ids, sql, datos):
        lista_ids.clear()
        nombres = []
        try:
            filas = Conexion.consultar(sql, datos)
        except pymysql.MySQLError as error:
            messagebox.showerror("Base de datos", f"No se pudieron cargar los datos:\n{error}")
            filas = []
        for fila in filas:
            lista_ids.append(fila[0])
            nombres.append(fila[1])
        combo["values"] = nombres
        combo.set("")

    def vaciar(combo, lista_ids):
        lista_ids.clear()
        combo["values"] = []
        combo.set("")

    def al_elegir_dep(evento):
        id_dep = ids_dep[combo_dep.current()]
        llenar(combo_ciudad, ids_ciudad,
               "SELECT id_ciudad, nombre FROM ciudad WHERE id_departamento = %s ORDER BY nombre", (id_dep,))
        vaciar(combo_zona, ids_zona)
        vaciar(combo_calle, ids_calle)

    def al_elegir_ciudad(evento):
        id_ciudad = ids_ciudad[combo_ciudad.current()]
        llenar(combo_zona, ids_zona,
               "SELECT id_zona, nombre FROM zona WHERE id_ciudad = %s ORDER BY nombre", (id_ciudad,))
        vaciar(combo_calle, ids_calle)

    def al_elegir_zona(evento):
        id_zona = ids_zona[combo_zona.current()]
        llenar(combo_calle, ids_calle,
               "SELECT id_calle, nombre FROM calles WHERE id_zona = %s ORDER BY nombre", (id_zona,))

    combo_dep.bind("<<ComboboxSelected>>", al_elegir_dep)
    combo_ciudad.bind("<<ComboboxSelected>>", al_elegir_ciudad)
    combo_zona.bind("<<ComboboxSelected>>", al_elegir_zona)

    def reiniciar():
        llenar(combo_dep, ids_dep, "SELECT id_departamento, nombre FROM departamentos ORDER BY nombre", ())
        vaciar(combo_ciudad, ids_ciudad)
        vaciar(combo_zona, ids_zona)
        vaciar(combo_calle, ids_calle)

    def obtener():
        if (combo_dep.current() == -1 or combo_ciudad.current() == -1
                or combo_zona.current() == -1 or combo_calle.current() == -1):
            return None
        return (ids_dep[combo_dep.current()], ids_ciudad[combo_ciudad.current()],
                ids_zona[combo_zona.current()], ids_calle[combo_calle.current()])

    reiniciar()
    return obtener, reiniciar


def obtener_o_crear_puerta(cursor, numero_puerta, id_calle):
    """Obtiene el id_puerta para la calle dada o crea un registro en numero_puerta."""
    cursor.execute(
        "SELECT id_puerta FROM numero_puerta WHERE numero = %s AND id_calle = %s LIMIT 1",
        (numero_puerta, id_calle),
    )
    fila = cursor.fetchone()
    if fila is not None:
        return fila[0]
    cursor.execute(
        "INSERT INTO numero_puerta (numero, id_calle) VALUES (%s, %s)",
        (numero_puerta, id_calle),
    )
    return cursor.lastrowid

