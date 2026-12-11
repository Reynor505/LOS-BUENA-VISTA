import csv
from tkinter import messagebox,filedialog,ttk
import tkinter as tk
import Componentes


def exportar_csv(datos, padre=None):
    if not datos:
        messagebox.showwarning("Sin datos", "No hay una donación vigente para exportar.", parent=padre)
        return
    filas, _sob, _monto, meses, _fecha = datos
    encabezados = ["NUMERO", "HOGAR", "CAPACIDAD", "OCUPADOS", "DISPONIBLES", "OCUPACION_%", "MENSUAL", "PERIODO"]
    filas_csv = [
        [num, nom, cap, ocu, max(0, cap - ocu), f"{(ocu / cap * 100) if cap > 0 else 0:.2f}%", f"{asig:.2f}", f"{asig * meses:.2f}"]
        for num, nom, cap, ocu, _req, asig in filas
    ]
    ct, ot, at = sum(r[2] for r in filas), sum(r[3] for r in filas), sum(r[5] for r in filas)
    filas_csv.append(["", "TOTAL", ct, ot, max(0, ct - ot), f"{(ot / ct * 100) if ct > 0 else 0:.2f}%", f"{at:.2f}", f"{at * meses:.2f}"])

    modal = tk.Toplevel(padre)
    modal.title("Vista previa de exportación CSV")
    modal.config(bg=Componentes.COLOR_FONDO)
    Componentes.centrar_ventana(modal, 900, 460)
    modal.transient(padre.winfo_toplevel() if padre else None)
    modal.grab_set()
    modal.bind("<Escape>", lambda e: modal.destroy())

    Componentes.crear_titulo(modal, "PREVISUALIZACIÓN CSV DE HOGARES Y PRESUPUESTO")
    marco = tk.Frame(modal, bg=Componentes.COLOR_FONDO)
    marco.pack(fill="both", expand=True, padx=20, pady=6)
    tree = ttk.Treeview(marco, columns=encabezados, show="headings")
    sb_y = tk.Scrollbar(marco, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb_y.set)
    for col in encabezados:
        tree.heading(col, text=col)
        tree.column(col, width=140 if col == "HOGAR" else 95, anchor="w" if col == "HOGAR" else "center")
    for fila in filas_csv:
        tree.insert("", "end", values=fila)
    tree.pack(side="left", fill="both", expand=True)
    sb_y.pack(side="right", fill="y")

    def guardar():
        ruta = filedialog.asksaveasfilename(parent=modal, title="Exportar presupuesto", defaultextension=".csv",
                                           initialfile="presupuesto_hogares.csv", filetypes=[("CSV", "*.csv")])
        if not ruta:
            return
        with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["NUMERO", "HOGAR", "CAPACIDAD", "OCUPADOS", "DISPONIBLES", "OCUPACION_PORCENTAJE",
                        "PRESUPUESTO_MENSUAL", "PRESUPUESTO_PERIODO"])
            w.writerows(filas_csv)
        modal.destroy()
        messagebox.showinfo("Exportado", f"Archivo guardado en:\n{ruta}", parent=padre)

    pie = tk.Frame(modal, bg=Componentes.COLOR_FONDO)
    pie.pack(fill="x", padx=20, pady=(4, 14))
    for txt, bg, cmd in (("GUARDAR CSV", Componentes.COLOR_BOTON, guardar), ("CANCELAR", Componentes.COLOR_MENU, modal.destroy)):
        tk.Button(pie, text=txt, font=(Componentes.FUENTE, 9, "bold"), bg=bg, fg="White", relief="flat",
                  cursor="hand2", padx=14, pady=7, command=cmd).pack(side="right", padx=(8, 0))
