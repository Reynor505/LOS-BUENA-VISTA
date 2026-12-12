import csv
from tkinter import messagebox, filedialog, ttk
import tkinter as tk
import Componentes

ENCABEZADOS_VISTA = ["NUMERO", "HOGAR", "CAPACIDAD", "OCUPADOS", "DISPONIBLES", "OCUPACION_%", "MENSUAL", "PERIODO"]
ENCABEZADOS_CSV = ["NUMERO", "HOGAR", "CAPACIDAD", "OCUPADOS", "DISPONIBLES", "OCUPACION_PORCENTAJE",
                   "PRESUPUESTO_MENSUAL", "PRESUPUESTO_PERIODO"]


def construir_filas(filas, meses):
    vista, para_csv = [], []

    def agregar(num, nom, cap, ocu, asig):
        pct = (ocu / cap * 100) if cap > 0 else 0
        disp = max(0, cap - ocu)
        mensual, periodo = round(asig, 2), round(asig * meses, 2)
        vista.append([num, nom, cap, ocu, disp, f"{pct:.2f}%", f"{mensual:,.2f}", f"{periodo:,.2f}"])
        para_csv.append([num, nom, cap, ocu, disp, f"{pct:.2f}", f"{mensual:.2f}", f"{periodo:.2f}"])

    for num, nom, cap, ocu, _req, asig in filas:
        agregar(num, nom, cap, ocu, asig)
    agregar("", "TOTAL", sum(r[2] for r in filas), sum(r[3] for r in filas), sum(r[5] for r in filas))
    return vista, para_csv


def exportar_csv(datos, padre=None):
    if not datos:
        messagebox.showwarning("Sin datos", "No hay una donación vigente para exportar.", parent=padre)
        return
    filas, _sob, _monto, meses, _fecha = datos
    filas_vista, filas_csv = construir_filas(filas, meses)

    modal = tk.Toplevel(padre)
    modal.title("Vista previa de exportación CSV")
    modal.config(bg=Componentes.COLOR_FONDO)
    Componentes.centrar_ventana(modal, 900, 460)
    modal.transient(padre.winfo_toplevel() if padre else None)
    modal.wait_visibility()  # grab_set falla si la ventana aún no es visible
    modal.grab_set()
    modal.bind("<Escape>", lambda e: modal.destroy())

    Componentes.crear_titulo(modal, "PREVISUALIZACIÓN CSV DE HOGARES Y PRESUPUESTO")
    marco = tk.Frame(modal, bg=Componentes.COLOR_FONDO)
    marco.pack(fill="both", expand=True, padx=20, pady=6)
    tree = ttk.Treeview(marco, columns=ENCABEZADOS_VISTA, show="headings")
    sb_y = tk.Scrollbar(marco, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb_y.set)
    for col in ENCABEZADOS_VISTA:
        tree.heading(col, text=col)
        tree.column(col, width=140 if col == "HOGAR" else 95, anchor="w" if col == "HOGAR" else "center")
    for fila in filas_vista:
        tree.insert("", "end", values=fila)
    tree.pack(side="left", fill="both", expand=True)
    sb_y.pack(side="right", fill="y")

    def guardar():
        ruta = filedialog.asksaveasfilename(parent=modal, title="Exportar presupuesto", defaultextension=".csv",
                                           initialfile="presupuesto_hogares.csv", filetypes=[("CSV", "*.csv")])
        if not ruta:
            return
        try:
            with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(ENCABEZADOS_CSV)
                w.writerows(filas_csv)
        except OSError as error:  # archivo abierto en Excel, sin permisos, disco lleno...
            messagebox.showerror("No se pudo guardar",
                                 f"No se pudo escribir el archivo.\nSi está abierto en Excel, ciérralo e inténtalo de nuevo.\n\n{error}",
                                 parent=modal)
            return
        modal.destroy()
        messagebox.showinfo("Exportado", f"Archivo guardado en:\n{ruta}", parent=padre)

    pie = tk.Frame(modal, bg=Componentes.COLOR_FONDO)
    pie.pack(fill="x", padx=20, pady=(4, 14))
    for txt, bg, cmd in (("GUARDAR CSV", Componentes.COLOR_BOTON, guardar), ("CANCELAR", Componentes.COLOR_MENU, modal.destroy)):
        tk.Button(pie, text=txt, font=(Componentes.FUENTE, 9, "bold"), bg=bg, fg="White", relief="flat",
                  cursor="hand2", padx=14, pady=7, command=cmd).pack(side="right", padx=(8, 0))
