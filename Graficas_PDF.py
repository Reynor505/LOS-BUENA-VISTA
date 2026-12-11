from datetime import date
import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageDraw, ImageFont, ImageTk
import Componentes

ANCHO_PAGINA = 1240
ALTO_PAGINA = 1754
COLOR_MENU = "#1F2B3A"
COLOR_BORDE = "#CBD5E1"
COLOR_TARJETA = "#F8FAFC"


def _cargar_fuente(tamano, negrita=False):
    candidatas = (
        ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
        if negrita
        else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    )
    for nombre in candidatas:
        try:
            return ImageFont.truetype(nombre, tamano)
        except OSError:
            continue
    return ImageFont.load_default()


def _dibujar_pastel_suave(diametro, valores, colores):
    escala = 2
    lado = diametro * escala
    lienzo = Image.new("RGBA", (lado, lado), (255, 255, 255, 0))
    draw = ImageDraw.Draw(lienzo)
    caja = (4, 4, lado - 5, lado - 5)
    total = sum(valores)

    if total <= 0:
        draw.ellipse(caja, fill="#CBD5E1", outline="white", width=4)
    else:
        ang = -90.0
        for idx, val in enumerate(valores):
            ext = (val / total) * 360.0
            if ext > 0:
                if ext >= 359.99:
                    draw.ellipse(caja, fill=colores[idx % len(colores)], outline="white", width=4)
                else:
                    draw.pieslice(
                        caja,
                        start=ang,
                        end=ang + ext,
                        fill=colores[idx % len(colores)],
                        outline="white",
                        width=4,
                    )
                ang += ext

    filtro = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
    return lienzo.resize((diametro, diametro), filtro)


def _dibujar_tarjeta_grafico(pagina, draw, caja, titulo, etiquetas, valores, conteos, colores):
    x0, y0, x1, y1 = caja
    draw.rounded_rectangle(caja, radius=14, fill=COLOR_TARJETA, outline=COLOR_BORDE, width=2)

    fuente_tit = _cargar_fuente(28, negrita=True)
    fuente_leg = _cargar_fuente(22, negrita=True)
    fuente_sub = _cargar_fuente(19, negrita=False)
    fuente_vacio = _cargar_fuente(22, negrita=True)

    draw.text(((x0 + x1) / 2, y0 + 42), titulo, font=fuente_tit, fill=COLOR_MENU, anchor="mm")
    draw.line((x0 + 36, y0 + 78, x1 - 36, y0 + 78), fill="#E2E8F0", width=2)

    diametro = 360
    px = int(x0 + 70)
    py = int(y0 + 125)
    pastel = _dibujar_pastel_suave(diametro, valores, colores)
    pagina.paste(pastel, (px, py), pastel)

    if sum(valores) <= 0:
        draw.text((px + diametro / 2, py + diametro / 2), "Sin datos", font=fuente_vacio, fill="#475569", anchor="mm")

    lx = px + diametro + 65
    ly_inicio = py + 55
    paso = 78 if len(etiquetas) <= 3 else 62
    for idx, (etiq, val, cnt) in enumerate(zip(etiquetas, valores, conteos)):
        ly = ly_inicio + idx * paso
        color = colores[idx % len(colores)]
        draw.rounded_rectangle((lx, ly - 11, lx + 24, ly + 13), radius=4, fill=color)
        draw.text((lx + 38, ly - 12), f"{etiq}", font=fuente_leg, fill=COLOR_MENU, anchor="lm")
        draw.text((lx + 38, ly + 16), f"{val:.2f}%  ({cnt} registros)", font=fuente_sub, fill="#475569", anchor="lm")


def generar_imagen_graficas(estadisticas):
    pagina = Image.new("RGB", (ANCHO_PAGINA, ALTO_PAGINA), "#FFFFFF")
    draw = ImageDraw.Draw(pagina)

    draw.rectangle((0, 0, ANCHO_PAGINA, 146), fill=COLOR_MENU)
    draw.rectangle((0, 146, ANCHO_PAGINA, 154), fill="#009FE3")

    margen_izq = 52
    if os.path.exists("LOGO_NEGATIVO.png"):
        try:
            logo = Image.open("LOGO_NEGATIVO.png").convert("RGBA")
            ratio = 64 / max(1, logo.height)
            filtro = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
            logo = logo.resize((max(1, int(logo.width * ratio)), 64), filtro)
            pagina.paste(logo, (margen_izq, 41), logo)
            margen_izq += logo.width + 28
        except OSError:
            pass

    f_header = _cargar_fuente(30, negrita=True)
    f_sub = _cargar_fuente(19, negrita=False)
    f_fecha = _cargar_fuente(18, negrita=True)
    hoy_txt = date.today().strftime("%d/%m/%Y")

    draw.text((margen_izq, 48), "REPORTE DE GRÁFICAS ESTADÍSTICAS", font=f_header, fill="#FFFFFF", anchor="lm")
    draw.text((margen_izq, 94), "Panel Inicial — Aldeas Infantiles SOS", font=f_sub, fill="#BAE6FD", anchor="lm")
    draw.text((ANCHO_PAGINA - 52, 94), f"Fecha: {hoy_txt}", font=f_fecha, fill="#E2E8F0", anchor="rm")

    kpis = [
        ("PARTICIPANTES", str(sum(estadisticas["totales_rango"])), "#004AAD"),
        ("CAPACIDAD TOTAL", str(estadisticas["cap_total"]), "#0284C7"),
        ("CUPOS OCUPADOS", f"{estadisticas['ocu_total']} ({estadisticas['porc_ocupacion']:.1f}%)", "#1F2B3A"),
        ("CUPOS DISPONIBLES", f"{estadisticas['disp_total']} ({estadisticas['porc_disponible']:.1f}%)", "#15803D"),
    ]
    f_kpi_tit = _cargar_fuente(15, negrita=True)
    f_kpi_val = _cargar_fuente(26, negrita=True)
    ancho_kpi = (ANCHO_PAGINA - 104 - 45) // 4
    for idx, (tit, val, col) in enumerate(kpis):
        kx0 = 52 + idx * (ancho_kpi + 15)
        kx1 = kx0 + ancho_kpi
        draw.rounded_rectangle((kx0, 184, kx1, 294), radius=10, fill="#F1F5F9", outline=COLOR_BORDE, width=2)
        draw.rectangle((kx0 + 1, 184, kx1 - 1, 192), fill=col)
        draw.text(((kx0 + kx1) / 2, 218), tit, font=f_kpi_tit, fill="#334155", anchor="mm")
        draw.text(((kx0 + kx1) / 2, 258), val, font=f_kpi_val, fill=col, anchor="mm")

    _dibujar_tarjeta_grafico(
        pagina,
        draw,
        (52, 326, ANCHO_PAGINA - 52, 956),
        "Niños por rango de edad",
        ["0-5 años", "6-11 años", "12-17 años"],
        estadisticas["porc_rango"],
        estadisticas["totales_rango"],
        ["#004AAD", "#009FE3", "#0284C7"],
    )

    _dibujar_tarjeta_grafico(
        pagina,
        draw,
        (52, 988, ANCHO_PAGINA - 52, 1618),
        "Ocupación de cupos",
        ["Ocupado", "Disponible"],
        [estadisticas["porc_ocupacion"], estadisticas["porc_disponible"]],
        [estadisticas["ocu_total"], estadisticas["disp_total"]],
        ["#1F2B3A", "#15803D"],
    )

    f_pie = _cargar_fuente(16, negrita=False)
    draw.line((52, 1665, ANCHO_PAGINA - 52, 1665), fill="#E2E8F0", width=2)
    draw.text(
        (ANCHO_PAGINA / 2, 1700),
        f"Sistema de Gestión - Aldeas SOS   |   Documento generado el {hoy_txt}",
        font=f_pie,
        fill="#64748B",
        anchor="mm",
    )
    return pagina


def previsualizar_y_exportar(estadisticas, padre=None):
    imagen_pdf = generar_imagen_graficas(estadisticas)

    modal = tk.Toplevel(padre)
    modal.title("Previsualización de Gráficas en PDF")
    modal.config(bg="#E2E8F0")
    modal.minsize(700, 560)
    Componentes.centrar_ventana(modal, 840, 740)
    if padre is not None:
        modal.transient(padre.winfo_toplevel())
    modal.grab_set()
    modal.bind("<Escape>", lambda e: modal.destroy())

    encabezado = tk.Frame(modal, bg=COLOR_MENU)
    encabezado.pack(fill="x")
    tk.Label(
        encabezado,
        text="PREVISUALIZACIÓN DE GRÁFICAS PARA EXPORTAR A PDF",
        font=(Componentes.FUENTE, 12, "bold"),
        bg=COLOR_MENU,
        fg="White",
        pady=12,
        padx=20,
    ).pack(side="left")

    pie = tk.Frame(modal, bg=Componentes.COLOR_FONDO, highlightbackground=COLOR_BORDE, highlightthickness=1)
    pie.pack(fill="x", side="bottom")

    def descargar_pdf():
        ruta = filedialog.asksaveasfilename(
            parent=modal,
            title="Guardar gráficas en PDF",
            defaultextension=".pdf",
            initialfile=f"graficas_panel_inicial_{date.today().strftime('%Y-%m-%d')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
        )
        if not ruta:
            return
        try:
            imagen_pdf.convert("RGB").save(ruta, "PDF", resolution=150.0)
        except OSError as error:
            messagebox.showerror("Error al exportar", f"No se pudo guardar el PDF:\n{error}", parent=modal)
            return
        modal.destroy()
        messagebox.showinfo("PDF guardado", f"El archivo PDF se guardó correctamente en:\n{ruta}", parent=padre)

    btn_descargar = tk.Button(
        pie,
        text="DESCARGAR PDF",
        font=(Componentes.FUENTE, 10, "bold"),
        bg=Componentes.COLOR_BOTON,
        fg="White",
        activebackground=Componentes.COLOR_BOTON_HOVER,
        activeforeground="White",
        relief="flat",
        cursor="hand2",
        padx=18,
        pady=8,
        command=descargar_pdf,
    )
    btn_descargar.pack(side="right", padx=(8, 16), pady=10)
    btn_descargar.bind("<Enter>", lambda e: btn_descargar.config(bg=Componentes.COLOR_BOTON_HOVER))
    btn_descargar.bind("<Leave>", lambda e: btn_descargar.config(bg=Componentes.COLOR_BOTON))

    btn_cerrar = tk.Button(
        pie,
        text="CERRAR",
        font=(Componentes.FUENTE, 10, "bold"),
        bg=COLOR_MENU,
        fg="White",
        activebackground="#2B3B4E",
        activeforeground="White",
        relief="flat",
        cursor="hand2",
        padx=16,
        pady=8,
        command=modal.destroy,
    )
    btn_cerrar.pack(side="right", pady=10)

    cuerpo = tk.Frame(modal, bg="#E2E8F0")
    cuerpo.pack(fill="both", expand=True)

    lienzo = tk.Canvas(cuerpo, bg="#E2E8F0", highlightthickness=0)
    barra = tk.Scrollbar(cuerpo, orient="vertical", command=lienzo.yview)
    lienzo.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    lienzo.pack(side="left", fill="both", expand=True)

    ancho_vista = 680
    alto_vista = int(ALTO_PAGINA * (ancho_vista / ANCHO_PAGINA))
    filtro = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
    img_prev = imagen_pdf.resize((ancho_vista, alto_vista), filtro)
    foto_prev = ImageTk.PhotoImage(img_prev)

    contenedor_hoja = tk.Frame(lienzo, bg="#E2E8F0", pady=18)
    hoja = tk.Label(
        contenedor_hoja,
        image=foto_prev,
        bg="White",
        highlightbackground="#94A3B8",
        highlightthickness=1,
    )
    hoja.image = foto_prev
    hoja.pack()

    win_id = lienzo.create_window((0, 0), window=contenedor_hoja, anchor="n")
    contenedor_hoja.bind("<Configure>", lambda e: lienzo.configure(scrollregion=lienzo.bbox("all")))
    lienzo.bind("<Configure>", lambda e: lienzo.coords(win_id, e.width / 2, 0))

    def rueda(evento):
        if lienzo.winfo_exists():
            lienzo.yview_scroll(int(-1 * (evento.delta / 120)), "units")

    lienzo.bind("<Enter>", lambda e: lienzo.bind_all("<MouseWheel>", rueda))
    lienzo.bind("<Leave>", lambda e: lienzo.unbind_all("<MouseWheel>"))
    lienzo.bind("<Destroy>", lambda e: lienzo.unbind_all("<MouseWheel>"))
