from datetime import date
import tkinter as tk
import pymysql
import Conexion
import Componentes

COLOR_TARJETA = "#F1F5F9"
COLORES_TARJETAS = ["#004AAD", "#15803D"]


def obtener_estadisticas():
    hoy = date.today()
    hogares_rows, part_rows = [], []
    try:
        hogares_rows = Conexion.consultar(
            "SELECT h.id_hogar, h.numero_hogar, h.nombre_hogar, h.capacidad, "
            "(SELECT COUNT(*) FROM asignacion_hogar a "
            "JOIN participantes p ON p.id_participante = a.id_participante "
            "WHERE a.id_hogar = h.id_hogar AND a.fecha_fin IS NULL "
            "AND p.id_participante NOT IN (SELECT id_participante FROM egreso)) "
            "FROM hogar h WHERE h.estado = 'activo' ORDER BY h.numero_hogar")
        part_rows = Conexion.consultar(
            "SELECT a.id_hogar, p.fecha_de_nacimiento FROM participantes p "
            "JOIN asignacion_hogar a ON a.id_participante = p.id_participante AND a.fecha_fin IS NULL "
            "WHERE p.id_participante NOT IN (SELECT id_participante FROM egreso)")
    except pymysql.MySQLError:
        pass

    indice_hogar = {h[0]: idx for idx, h in enumerate(hogares_rows)}
    m1 = [[0, 0, 0] for _ in hogares_rows]
    for id_hog, fnac in part_rows:
        if id_hog in indice_hogar and fnac is not None:
            edad = hoy.year - fnac.year - ((hoy.month, hoy.day) < (fnac.month, fnac.day))
            m1[indice_hogar[id_hog]][0 if edad <= 5 else (1 if edad <= 11 else 2)] += 1

    totales_rango = [sum(fila[col] for fila in m1) for col in range(3)]
    total_m1 = sum(totales_rango)
    porc_rango = [round((c / total_m1) * 100, 2) if total_m1 > 0 else 0.0 for c in totales_rango]
    hogares = [(h[1], h[2], int(h[3]), int(h[4]), max(0, int(h[3]) - int(h[4]))) for h in hogares_rows]
    cap_total = sum(h[2] for h in hogares)
    ocu_total = sum(h[3] for h in hogares)
    disp_total = max(0, cap_total - ocu_total)
    porc_ocupacion = round((ocu_total / cap_total) * 100, 2) if cap_total > 0 else 0.0
    porc_disponible = round((disp_total / cap_total) * 100, 2) if cap_total > 0 else 0.0
    return {
        "m1": m1, "totales_rango": totales_rango, "porc_rango": porc_rango,
        "hogares": hogares, "cap_total": cap_total, "ocu_total": ocu_total,
        "disp_total": disp_total, "porc_ocupacion": porc_ocupacion, "porc_disponible": porc_disponible,
    }


def _crear_tabla_simple(padre, encabezados, filas, fila_total=None):
    cont = tk.Frame(padre, bg="White", highlightbackground="#CBD5E1", highlightthickness=1)
    cont.pack(fill="both", expand=True)
    for col_idx, texto in enumerate(encabezados):
        cont.grid_columnconfigure(col_idx, weight=2 if col_idx == 0 else 1)
        tk.Label(cont, text=texto, font=(Componentes.FUENTE, 9, "bold"), bg=Componentes.COLOR_SECCION,
                 fg=Componentes.COLOR_MENU, pady=7, padx=6, anchor="w" if col_idx == 0 else "center"
                 ).grid(row=0, column=col_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
    if not filas:
        tk.Label(cont, text="Sin datos registrados", font=(Componentes.FUENTE, 9), bg="White",
                 fg="#64748B", pady=12).grid(row=1, column=0, columnspan=len(encabezados), sticky="nsew")
        fila_idx_final = 2
    else:
        for r_idx, fila in enumerate(filas, start=1):
            bg = "#FFFFFF" if r_idx % 2 == 1 else "#F8FAFC"
            for col_idx, val in enumerate(fila):
                tk.Label(cont, text=str(val), font=(Componentes.FUENTE, 9), bg=bg, fg=Componentes.COLOR_TEXTO,
                         pady=5, padx=6, anchor="w" if col_idx == 0 else "center").grid(row=r_idx, column=col_idx, sticky="nsew")
        fila_idx_final = len(filas) + 1
    if fila_total is not None:
        for col_idx, val in enumerate(fila_total):
            tk.Label(cont, text=str(val), font=(Componentes.FUENTE, 9, "bold"), bg="#E2E8F0", fg=Componentes.COLOR_MENU,
                     pady=6, padx=6, anchor="w" if col_idx == 0 else "center"
                     ).grid(row=fila_idx_final, column=col_idx, sticky="nsew", pady=(1, 0))


def mostrar(contenedor):
    Componentes.limpiar_contenedor(contenedor)
    Componentes.crear_titulo(contenedor, "APARTADO MATEMÁTICO")
    cuerpo = Componentes.crear_contenedor_desplazable(contenedor)
    est = obtener_estadisticas()

    marco_tarjetas = tk.Frame(cuerpo, bg=Componentes.COLOR_FONDO)
    marco_tarjetas.pack(fill="x", padx=12, pady=(0, 12))
    tarjetas_info = [
        ("TOTAL CUPOS (1ᵀ·C)", str(est["cap_total"]), f"Ocupados: {est['ocu_total']} ({est['porc_ocupacion']:.1f}%)"),
        ("CUPOS LIBRES (D)", str(est["disp_total"]), f"Disponible: {est['porc_disponible']:.1f}%"),
    ]
    for idx, (titulo_t, valor_t, sub_t) in enumerate(tarjetas_info):
        marco_tarjetas.grid_columnconfigure(idx, weight=1, uniform="tarj_mat")
        tarjeta = tk.Frame(marco_tarjetas, bg=COLOR_TARJETA, height=118, highlightbackground="#CBD5E1", highlightthickness=1)
        tarjeta.pack_propagate(False)
        tarjeta.grid(row=0, column=idx, padx=8, pady=4, sticky="nsew")
        tk.Frame(tarjeta, bg=COLORES_TARJETAS[idx], height=4).pack(fill="x")
        tk.Label(tarjeta, text=titulo_t, font=(Componentes.FUENTE, 9, "bold"), bg=COLOR_TARJETA, fg="#1E293B").pack(pady=(10, 2))
        tk.Label(tarjeta, text=valor_t, font=(Componentes.FUENTE, 24, "bold"), bg=COLOR_TARJETA, fg=COLORES_TARJETAS[idx]).pack()
        tk.Label(tarjeta, text=sub_t, font=(Componentes.FUENTE, 8), bg=COLOR_TARJETA, fg="#475569").pack(pady=(0, 6))

    tk.Label(cuerpo, text="SECCIÓN 1: MATRICES M₁ (EDADES POR HOGAR) Y C (CAPACIDAD / OCUPADOS / LIBRES)",
             font=(Componentes.FUENTE, 12, "bold"), bg=Componentes.COLOR_FONDO, fg=Componentes.COLOR_BOTON).pack(anchor="w", padx=20, pady=(4, 6))
    sec1 = tk.Frame(cuerpo, bg=Componentes.COLOR_FONDO)
    sec1.pack(fill="x", padx=20, pady=(0, 14))
    sec1.grid_columnconfigure(0, weight=1, uniform="sec1")
    sec1.grid_columnconfigure(1, weight=1, uniform="sec1")

    col_m1 = tk.Frame(sec1, bg=Componentes.COLOR_FONDO)
    col_m1.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
    tk.Label(col_m1, text="Matriz M₁ — Edades por Hogar", font=(Componentes.FUENTE, 10, "bold"),
             bg=Componentes.COLOR_FONDO, fg=Componentes.COLOR_MENU).pack(anchor="w", pady=(0, 4))
    filas_m1 = [[f"{num} - {nom}", *est["m1"][i], sum(est["m1"][i])] for i, (num, nom, *_r) in enumerate(est["hogares"])]
    tr = est["totales_rango"]
    _crear_tabla_simple(col_m1, ["HOGAR", "0-5", "6-11", "12-17", "TOTAL"], filas_m1, ["TOTAL (1ᵀ·M₁)", *tr, sum(tr)])

    col_c = tk.Frame(sec1, bg=Componentes.COLOR_FONDO)
    col_c.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
    tk.Label(col_c, text="Matriz C — Capacidad, Ocupados y Libres", font=(Componentes.FUENTE, 10, "bold"),
             bg=Componentes.COLOR_FONDO, fg=Componentes.COLOR_MENU).pack(anchor="w", pady=(0, 4))
    filas_c = [[f"{num} - {nom}", cap, ocu, disp, f"{(ocu / cap * 100.0) if cap > 0 else 0.0:.1f}%"]
               for num, nom, cap, ocu, disp in est["hogares"]]
    _crear_tabla_simple(col_c, ["HOGAR", "CAPACIDAD", "OCUPADOS", "LIBRES (D)", "% OCUP."], filas_c,
                        ["TOTAL (1ᵀ·C)", est["cap_total"], est["ocu_total"], est["disp_total"], f"{est['porc_ocupacion']:.1f}%"])
