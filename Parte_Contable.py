import csv
from datetime import date
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pymysql
import Componentes
import Conexion
import Login2_0
import Tabla

COSTO_NINO, COSTO_HOGAR, COSTO_CUIDADORA, RESERVA = 2680, 660, 3800, 0.22


def es_directivo():
    return (Login2_0.rol_actual or "").strip().lower() in ("administrador", "director")


def calcular_presupuestos(hogares, monto, meses):
    reqs = [ocu * COSTO_NINO + COSTO_HOGAR + cui * COSTO_CUIDADORA for _n, _nom, _c, ocu, cui in hogares]
    neto, total_req = (monto / meses) * (1 - RESERVA), sum(reqs)
    filas = [(num, nom, cap, ocu, req, req if neto >= total_req else (neto * req / total_req if total_req > 0 else 0.0))
             for (num, nom, cap, ocu, _cui), req in zip(hogares, reqs)]
    return filas, neto - sum(f[5] for f in filas)


def obtener_presupuestos():
    try:
        don = Conexion.consultar("SELECT monto, meses_cobertura, fecha FROM donacion ORDER BY id_donacion DESC LIMIT 1")
        if not don:
            return None
        monto, meses, fecha = float(don[0][0]), int(don[0][1]), don[0][2]
        hogares = Conexion.consultar(
            "SELECT h.numero_hogar, h.nombre_hogar, h.capacidad, "
            "(SELECT COUNT(*) FROM asignacion_hogar a WHERE a.id_hogar = h.id_hogar AND a.fecha_fin IS NULL), "
            "(SELECT COUNT(*) FROM cuidadora cu WHERE cu.id_hogar = h.id_hogar AND cu.estado = 'activo') "
            "FROM hogar h WHERE h.estado = 'activo' ORDER BY h.numero_hogar")
    except pymysql.MySQLError as error:
        messagebox.showerror("Base de datos", Conexion.mensaje_error(error))
        return None
    filas, sobrante = calcular_presupuestos(hogares, monto, meses)
    return filas, sobrante, monto, meses, fecha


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


def mostrar(contenedor):
    Componentes.limpiar_contenedor(contenedor)
    if not es_directivo():
        tk.Label(contenedor, text="Sin permiso", font=(Componentes.FUENTE, 14, "bold"), bg=Componentes.COLOR_FONDO, fg="#B91C1C").pack(expand=True)
        return
    Componentes.crear_titulo(contenedor, "PARTE CONTABLE")
    marco = Componentes.crear_marco(contenedor)
    ent_monto = Componentes.crear_campo(marco, "DONACIÓN (Bs)", 0, 0)
    ent_meses = Componentes.crear_campo(marco, "MESES QUE CUBRE", 0, 1)
    ent_meses.insert(0, "12")
    datos = obtener_presupuestos()

    def guardar_donacion():
        try:
            monto, meses = float(ent_monto.get().strip().replace(",", ".")), int(ent_meses.get().strip())
        except ValueError:
            messagebox.showwarning("Datos inválidos", "Ingresa un monto y meses numéricos válidos.", parent=contenedor)
            return
        if monto <= 0 or monto > 9999999999.99 or not (1 <= meses <= 120):
            messagebox.showwarning("Datos inválidos", "Monto > 0 (máx 9,999,999,999.99) y meses entre 1 y 120.", parent=contenedor)
            return
        if not messagebox.askyesno("Confirmar", f"¿Guardar donación de Bs {monto:,.2f} para {meses} meses?", parent=contenedor):
            return
        conex = None
        try:
            conex = Conexion.conectar()
            conex.cursor().execute("INSERT INTO donacion (monto, meses_cobertura, fecha) VALUES (%s, %s, %s)", (round(monto, 2), meses, date.today()))
            conex.commit()
        except pymysql.MySQLError as error:
            if conex:
                conex.rollback()
            messagebox.showerror("Error al guardar", Conexion.mensaje_error(error), parent=contenedor)
            return
        finally:
            if conex:
                conex.close()
        mostrar(contenedor)

    barra = tk.Frame(contenedor, bg=Componentes.COLOR_FONDO)
    barra.pack(fill="x", padx=20, pady=6)
    for txt, cmd in (("EXPORTAR CSV", lambda: exportar_csv(datos, contenedor)), ("GUARDAR DONACIÓN", guardar_donacion)):
        tk.Button(barra, text=txt, font=(Componentes.FUENTE, 9, "bold"), bg=Componentes.COLOR_BOTON, fg="White",
                  activebackground=Componentes.COLOR_BOTON_HOVER, activeforeground="White", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=cmd).pack(side="right", padx=(8, 0))
    vigente = f"Donación vigente: Bs {datos[2]:,.2f} | {datos[3]} meses | {datos[4]}" if datos else "Sin donaciones guardadas"
    tk.Label(barra, text=vigente, font=(Componentes.FUENTE, 10, "bold"), bg=Componentes.COLOR_FONDO, fg=Componentes.COLOR_MENU).pack(side="left")

    anchos = [240, 100, 100, 140, 140]
    tabla = Tabla.crear_tabla(contenedor, ["HOGAR", "CAPACIDAD", "OCUPADOS", "REQUERIDO", "ASIGNADO"], anchos)
    if datos:
        filas, sobrante, *_r = datos
        for num, nom, cap, ocu, req, asig in filas:
            Tabla.agregar_fila(tabla, [f"{num} - {nom}", cap, ocu, f"{req:,.2f}", f"{asig:,.2f}"], anchos)
        Tabla.agregar_fila(tabla, [f"TOTAL (Sobrante: Bs {sobrante:,.2f})", sum(r[2] for r in filas),
                                   sum(r[3] for r in filas), f"{sum(r[4] for r in filas):,.2f}", f"{sum(r[5] for r in filas):,.2f}"], anchos)
