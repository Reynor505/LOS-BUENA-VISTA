import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import pymysql
import Conexion
import Componentes
import Login2_0
import Participantes
import Cuidadoras
import Hogares
import Resumen_Hogares
import Resumen_Participantes
import Resumen_Cuidadoras
import Matematicas
import Parte_Contable
import Graficas_PDF
import Tabla
import Reportes_csv


COLOR_MENU = "#1F2B3A"
COLOR_MENU_HOVER = "#2B3B4E"
COLOR_SELECCION = "#7CCFF1"
COLOR_TARJETA = "#F1F5F9"
COLORES_ACENTO = ["#004AAD", "#009FE3", "#1F2B3A", "#0284C7"]


def _dibujar_pastel(canvas, titulo, etiquetas, valores, colores, caja):
    x0, y0, x1, y1 = caja
    canvas.create_text((x0 + x1) / 2, y0 + 14, text=titulo, font=(Componentes.FUENTE, 10, "bold"), fill=COLOR_MENU)
    lado = max(20, min((x1 - x0) * 0.44, y1 - y0 - 38))
    cx, cy = x0 + 20 + lado / 2, y0 + 28 + lado / 2
    total = sum(valores)
    if total <= 0:
        canvas.create_oval(cx - lado / 2, cy - lado / 2, cx + lado / 2, cy + lado / 2, fill="#CBD5E1", outline="White")
        canvas.create_text(cx, cy, text="Sin datos", font=(Componentes.FUENTE, 9, "bold"), fill="#475569")
    else:
        ang = 90.0
        for i, val in enumerate(valores):
            ext = (val / total) * 360.0
            if ext > 0:
                canvas.create_arc(cx - lado / 2, cy - lado / 2, cx + lado / 2, cy + lado / 2,
                                  start=ang, extent=-min(ext, 359.99), fill=colores[i % len(colores)], outline="White", width=1.5)
                ang -= ext
    lx, ly0 = cx + lado / 2 + 18, y0 + 36
    for i, (etiq, val) in enumerate(zip(etiquetas, valores)):
        ly = ly0 + i * 22
        canvas.create_rectangle(lx, ly - 5, lx + 12, ly + 5, fill=colores[i % len(colores)], outline="")
        canvas.create_text(lx + 18, ly, text=f"{etiq}: {val:.2f}%", anchor="w", font=(Componentes.FUENTE, 9, "bold"), fill="#334155")


def mostrar_resumen(contenedor, al_navegar=None):
    Componentes.limpiar_contenedor(contenedor)
    Componentes.crear_titulo(contenedor, "PANEL INICIAL")

    marco_tarjetas = tk.Frame(contenedor, bg="White")
    marco_tarjetas.pack(fill="x", padx=12, pady=(4, 8))
    for i in range(4):
        marco_tarjetas.grid_columnconfigure(i, weight=1, uniform="col")

    titulos = ["PARTICIPANTES\nACTIVOS", "HOGARES\nACTIVOS", "EGRESOS", "SEGUIMIENTOS"]
    destinos_tarjeta = [
        "Resumen-Participantes",
        "Resumen - Hogares",
        "Resumen-Participantes",
        None,
    ]
    consultas = [
        "SELECT COUNT(*) FROM participantes WHERE id_participante NOT IN (SELECT id_participante FROM egreso)",
        "SELECT COUNT(*) FROM hogar WHERE estado = 'activo'",
        "SELECT COUNT(*) FROM egreso",
        "SELECT COUNT(*) FROM seguimiento_egreso"]

    for i in range(4):
        try:
            numero = Conexion.consultar(consultas[i])[0][0]
        except pymysql.MySQLError:
            numero = "-"

        tarjeta = tk.Frame(marco_tarjetas, bg=COLOR_TARJETA, height=135,
                           highlightbackground="#CBD5E1", highlightthickness=1)
        tarjeta.pack_propagate(False)
        tarjeta.grid(row=0, column=i, padx=8, pady=4, sticky="nsew")

        barra_sup = tk.Frame(tarjeta, bg=COLORES_ACENTO[i], height=5)
        barra_sup.pack(fill="x")
        lbl_tit = tk.Label(tarjeta, text=titulos[i], font=("Segoe UI", 11, "bold"),
                           bg=COLOR_TARJETA, fg="#1E293B")
        lbl_tit.pack(pady=(12, 0))
        lbl_num = tk.Label(tarjeta, text=str(numero), font=("Segoe UI", 34, "bold"),
                           bg=COLOR_TARJETA, fg=COLORES_ACENTO[i])
        lbl_num.pack(expand=True)

        destino = destinos_tarjeta[i]
        if al_navegar is not None and destino is not None:
            for w in (tarjeta, barra_sup, lbl_tit, lbl_num):
                w.config(cursor="hand2")
                w.bind("<Button-1>", lambda e, d=destino: al_navegar(d))

    estadisticas = Matematicas.obtener_estadisticas()

    panel_inferior = tk.Frame(contenedor, bg="White")
    panel_inferior.pack(fill="both", expand=True, padx=20, pady=(4, 16))
    panel_inferior.grid_columnconfigure(0, weight=1, uniform="panel_inf")
    panel_inferior.grid_columnconfigure(1, weight=1, uniform="panel_inf")
    panel_inferior.grid_rowconfigure(0, weight=1)

    
    marco_graficos = tk.Frame(panel_inferior, bg="#F8FAFC", highlightbackground="#CBD5E1", highlightthickness=1)
    marco_graficos.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

    pie_graficos = tk.Frame(marco_graficos, bg=Componentes.COLOR_SECCION)
    pie_graficos.pack(fill="x", side="bottom")
    btn_pdf = tk.Button(
        pie_graficos, text="EXPORTAR PDF", font=(Componentes.FUENTE, 9, "bold"),
        bg=Componentes.COLOR_BOTON, fg="White", activebackground=Componentes.COLOR_BOTON_HOVER,
        activeforeground="White", relief="flat", cursor="hand2", padx=14, pady=5,
        command=lambda: Graficas_PDF.previsualizar_y_exportar(estadisticas, contenedor),
    )
    btn_pdf.pack(side="right", padx=10, pady=5)
    btn_pdf.bind("<Enter>", lambda e: btn_pdf.config(bg=Componentes.COLOR_BOTON_HOVER))
    btn_pdf.bind("<Leave>", lambda e: btn_pdf.config(bg=Componentes.COLOR_BOTON))

    canvas_graf = tk.Canvas(marco_graficos, bg="#F8FAFC", highlightthickness=0)
    canvas_graf.pack(fill="both", expand=True, padx=6, pady=6)

    def redibujar_pasteles(e=None):
        w, h = canvas_graf.winfo_width(), canvas_graf.winfo_height()
        if w < 120 or h < 120:
            return
        canvas_graf.delete("all")
        _dibujar_pastel(canvas_graf, "Niños por rango de edad", ["0-5 años", "6-11 años", "12-17 años"],
                        estadisticas["porc_rango"], ["#004AAD", "#009FE3", "#0284C7"], (0, 0, w, h / 2))
        _dibujar_pastel(canvas_graf, "Ocupación de cupos", ["Ocupado", "Disponible"],
                        [estadisticas["porc_ocupacion"], estadisticas["porc_disponible"]],
                        ["#1F2B3A", "#15803D"], (0, h / 2, w, h))

    canvas_graf.bind("<Configure>", redibujar_pasteles)


    marco_derecho = tk.Frame(panel_inferior, bg="White", highlightbackground="#CBD5E1", highlightthickness=1)
    marco_derecho.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

    es_admin = (Login2_0.rol_actual or "").strip().lower() == "administrador"

    if es_admin:
        tk.Label(marco_derecho, text="REGISTRO DE ACCESO DE USUARIOS", font=("Segoe UI", 11, "bold"),
                 bg=COLOR_MENU, fg="White", pady=9).pack(fill="x")

        pie_export = tk.Frame(marco_derecho, bg=Componentes.COLOR_SECCION)
        pie_export.pack(fill="x", side="bottom")
        btn_exportar = tk.Button(
            pie_export, text="EXPORTAR CSV", font=(Componentes.FUENTE, 9, "bold"),
            bg=Componentes.COLOR_BOTON, fg="White", activebackground=Componentes.COLOR_BOTON_HOVER,
            activeforeground="White", relief="flat", cursor="hand2", padx=14, pady=5,
            command=lambda: Reportes_csv.exportar_csv(Parte_Contable.obtener_presupuestos(), contenedor),
        )
        btn_exportar.pack(side="right", padx=10, pady=5)
        btn_exportar.bind("<Enter>", lambda e: btn_exportar.config(bg=Componentes.COLOR_BOTON_HOVER))
        btn_exportar.bind("<Leave>", lambda e: btn_exportar.config(bg=Componentes.COLOR_BOTON))

        anchos_acc = [150, 125, 90]
        tabla_acc = Tabla.crear_tabla(marco_derecho, ["USUARIO", "FECHA Y HORA", "RESULTADO"], anchos_acc)
        try:
            accesos = Conexion.consultar(
                "SELECT CONCAT(u.nombre, ' ', u.apellido, ' (', u.nombre_usuario, ')'), "
                "r.fecha_hora, r.resultado "
                "FROM registro_acceso r "
                "JOIN usuario u ON u.id_usuario = r.id_usuario "
                "ORDER BY r.fecha_hora DESC, r.id_registro DESC LIMIT 50")
            for usr, fhora, res in accesos:
                fecha_txt = fhora.strftime("%Y-%m-%d %H:%M") if hasattr(fhora, "strftime") else str(fhora)
                Tabla.agregar_fila(tabla_acc, [usr, fecha_txt, res.upper()], anchos_acc, lineas=2)
        except pymysql.MySQLError as error:
            tk.Label(marco_derecho, text=f"Error al cargar accesos:\n{error}",
                     bg="White", fg="#B91C1C").pack(pady=10)
    else:
        tk.Label(marco_derecho, text="CAPACIDAD Y OCUPACIÓN POR HOGAR", font=("Segoe UI", 11, "bold"),
                 bg=COLOR_MENU, fg="White", pady=9).pack(fill="x")
        resumen_txt = (f"Total: Capacidad {estadisticas['cap_total']}   |   "
                       f"Ocupado {estadisticas['ocu_total']}   |   "
                       f"Disponible {estadisticas['disp_total']}")
        tk.Label(marco_derecho, text=resumen_txt, font=("Segoe UI", 9, "bold"),
                 bg=Componentes.COLOR_SECCION, fg=COLOR_MENU, pady=7).pack(fill="x", side="bottom")

        anchos_hog = [145, 75, 70, 75]
        tabla_hog = Tabla.crear_tabla(marco_derecho, ["HOGAR", "CAPACIDAD", "OCUPADO", "DISPONIBLE"], anchos_hog)
        for num, nom, cap, ocu, disp in estadisticas["hogares"]:
            Tabla.agregar_fila(tabla_hog, [f"{num} - {nom}", cap, ocu, disp], anchos_hog)


def abrir_panel():
    cerrar_sesion_solicitado = False

    ventana=tk.Tk()
    ventana.title("Sistema de Gestión - Aldeas SOS")
    ventana.minsize(1000, 640)
    Componentes.centrar_ventana(ventana, 1200, 690)
    Componentes.maximizar_ventana(ventana)

    panel_izquierdo=tk.Frame(ventana,bg=COLOR_MENU,width=280)
    panel_izquierdo.pack_propagate(False)
    panel_izquierdo.pack(side="left",fill="y")

    panel_derecho=tk.Frame(ventana,bg="White")
    panel_derecho.pack_propagate(False)
    panel_derecho.pack(fill="both",expand=True)

    tk.Label(panel_izquierdo,text="GESTIÓN\nDE HOGARES",font=("Segoe UI",16,"bold"),
             bg=COLOR_MENU,fg="White").pack(pady=(12, 8))

    tarjeta_rol = tk.Frame(panel_izquierdo, bg="#2B3B4E", highlightbackground="#3B4D63", highlightthickness=1)
    tarjeta_rol.pack(fill="x", padx=16, pady=(0, 8))
    nombre_usuario = Login2_0.usuario_actual or "Usuario"
    rol_usuario = Login2_0.rol_actual or "Sin rol"
    tk.Label(tarjeta_rol, text=nombre_usuario, font=("Segoe UI", 10, "bold"),
             bg="#2B3B4E", fg="White", anchor="w").pack(fill="x", padx=12, pady=(5, 0))
    tk.Label(tarjeta_rol, text=f"Rol: {rol_usuario}", font=("Segoe UI", 9, "bold"),
             bg="#2B3B4E", fg="#7CCFF1", anchor="w").pack(fill="x", padx=12, pady=(1, 5))

    tk.Frame(panel_izquierdo, bg="#334155", height=1).pack(fill="x", padx=20, pady=(0, 6))

    rol_norm = (rol_usuario or "").strip().lower()
    if rol_norm == "administrador":
        Nombres = [
            "Panel inicial", "Participantes", "Cuidadoras", "Hogares",
            "Resumen - Hogares", "Resumen-Participantes", "Resumen-Cuidadoras", "Apartado Matemático", "Parte Contable",
        ]
    elif rol_norm == "trabajador social":
        Nombres = [
            "Panel inicial", "Participantes", "Resumen - Hogares", "Resumen-Participantes", "Resumen-Cuidadoras", "Apartado Matemático",
        ]
    else:
        Nombres = [
            "Panel inicial", "Resumen - Hogares", "Resumen-Participantes", "Resumen-Cuidadoras", "Apartado Matemático",
        ]
    botones=[]
    actual = {"nombre": "Panel inicial"}

    def seleccionar(nombre):
        actual["nombre"] = nombre
        for i in range(len(Nombres)):
            if Nombres[i] == nombre:
                botones[i].config(bg=COLOR_SELECCION, fg=COLOR_MENU)
            else:
                botones[i].config(bg=COLOR_MENU, fg="White")

        match nombre:
            case "Panel inicial":
                mostrar_resumen(panel_derecho, al_navegar=seleccionar)
            case "Participantes":
                Participantes.mostrar(panel_derecho)
            case "Cuidadoras":
                Cuidadoras.mostrar(panel_derecho)
            case "Hogares":
                Hogares.mostrar(panel_derecho)
            case "Resumen - Hogares":
                Resumen_Hogares.mostrar(panel_derecho)
            case "Resumen-Participantes":
                Resumen_Participantes.mostrar(panel_derecho)
            case "Resumen-Cuidadoras":
                Resumen_Cuidadoras.mostrar(panel_derecho)
            case "Apartado Matemático":
                Matematicas.mostrar(panel_derecho)
            case "Parte Contable":
                Parte_Contable.mostrar(panel_derecho)

    def cerrar_sesion():
        nonlocal cerrar_sesion_solicitado
        if messagebox.askyesno("Cerrar sesión", "¿Deseas cerrar la sesión actual?"):
            cerrar_sesion_solicitado = True
            ventana.destroy()

    Abrir_imagen=Image.open("LOGO_NEGATIVO.png").convert("RGBA")
    filtro = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
    Imagen_redimensionada=Abrir_imagen.resize((180,60), filtro)
    Imagen_logo=ImageTk.PhotoImage(Imagen_redimensionada)
    lbl_logo = tk.Label(panel_izquierdo,image=Imagen_logo,bg=COLOR_MENU,fg="White")
    lbl_logo.image = Imagen_logo
    lbl_logo.pack(side="bottom",padx=15,pady=(4,10))

    btn_cerrar = tk.Button(panel_izquierdo, text="CERRAR SESIÓN", font=("Segoe UI", 10, "bold"),
                           bg="#991B1B", fg="White", activebackground="#B91C1C", activeforeground="White",
                           relief="flat", cursor="hand2", pady=7, command=cerrar_sesion)
    btn_cerrar.pack(side="bottom", fill="x", padx=16, pady=(4, 6))
    btn_cerrar.bind("<Enter>", lambda e: btn_cerrar.config(bg="#B91C1C"))
    btn_cerrar.bind("<Leave>", lambda e: btn_cerrar.config(bg="#991B1B"))

    for nombre in Nombres:
        boton=tk.Button(panel_izquierdo,
                        text=nombre.upper(),
                        font=("Segoe UI",10,"bold"),
                        bg=COLOR_MENU,
                        fg="White",
                        pady=6,
                        relief="flat",activebackground=COLOR_SELECCION,
                        activeforeground=COLOR_MENU,anchor="w",padx=20,
                        cursor="hand2",
                        command=lambda n=nombre: seleccionar(n))
        boton.pack(fill="x",pady=(1,0))
        boton.bind("<Enter>", lambda e, b=boton, n=nombre: b.config(bg=COLOR_MENU_HOVER) if actual["nombre"] != n else None)
        boton.bind("<Leave>", lambda e, b=boton, n=nombre: b.config(bg=COLOR_MENU) if actual["nombre"] != n else None)
        botones.append(boton)
    
    ventana.bind("<F5>", lambda e: seleccionar(actual["nombre"]))
    seleccionar("Panel inicial")

    ventana.mainloop()
    return cerrar_sesion_solicitado
