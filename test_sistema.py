import csv
from datetime import date
import os
import tempfile
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch

import Matematicas
import Panel_Inicial
import Parte_Contable
import Reportes


def _fake_consultar_factory(hogares, participantes, egresos, activos_count=None):
    if activos_count is None:
        activos_count = len(participantes)

    def _fake_consultar(sql, datos=()):
        s = " ".join(sql.split()).lower()
        if "from hogar h" in s:
            return hogares
        if "from participantes p join asignacion_hogar" in s:
            return participantes
        if "from egreso e" in s:
            return egresos
        if "select count(*) from participantes" in s:
            return ((activos_count,),)
        return ()

    return _fake_consultar


def _recolectar_widgets(widget):
    todos = [widget]
    for hijo in widget.winfo_children():
        todos.extend(_recolectar_widgets(hijo))
    return todos


class TestSistemaMatematicas(unittest.TestCase):
    def setUp(self):
        hoy = date.today()
        self.hogares_mock = (
            (1, 1, "Hogar Esperanza", 8, 2),
            (2, 2, "Hogar Alegría", 6, 1),
        )
        self.part_mock = (
            (1, date(hoy.year - 4, hoy.month, min(hoy.day, 28))),   # 0-5
            (1, date(hoy.year - 9, hoy.month, min(hoy.day, 28))),   # 6-11
            (2, date(hoy.year - 15, hoy.month, min(hoy.day, 28))),  # 12-17
        )
        self.egresos_mock = (
            (date(2024, 10, 1), date(2006, 5, 10)),
        )

    def test_obtener_estadisticas_bd_claves_requeridas(self):
        fake = _fake_consultar_factory(self.hogares_mock, self.part_mock, self.egresos_mock)
        with patch("Matematicas.Conexion.consultar", side_effect=fake):
            est = Matematicas.obtener_estadisticas_bd(4)

        claves = [
            "cap_total", "ocu_total", "disp_total", "porc_ocupacion", "porc_disponible",
            "m1", "c", "totales_rango", "hogares", "markov_T", "markov_estados",
            "markov_v0", "markov_vk", "markov_conteo_v0", "markov_k",
            "markov_proyeccion", "markov_serie", "markov_N", "markov_t_esperado",
        ]
        for clave in claves:
            self.assertIn(clave, est)
        self.assertEqual(est["markov_k"], 4)

    def test_matrices_m1_y_c_calculos(self):
        fake = _fake_consultar_factory(self.hogares_mock, self.part_mock, self.egresos_mock)
        with patch("Matematicas.Conexion.consultar", side_effect=fake):
            est = Matematicas.obtener_estadisticas_bd(3)

        self.assertEqual(est["m1"], [[1, 1, 0], [0, 0, 1]])
        self.assertEqual(est["totales_rango"], [1, 1, 1])
        self.assertEqual(est["c"], [[8, 2], [6, 1]])
        self.assertEqual(est["cap_total"], 14)
        self.assertEqual(est["ocu_total"], 3)
        self.assertEqual(est["disp_total"], 11)
        self.assertAlmostEqual(est["porc_ocupacion"] + est["porc_disponible"], 100.0, places=2)

    def test_markov_matriz_transicion_y_vectores(self):
        fake = _fake_consultar_factory(self.hogares_mock, self.part_mock, self.egresos_mock)
        with patch("Matematicas.Conexion.consultar", side_effect=fake):
            est = Matematicas.obtener_estadisticas_bd(5)

        t_mat = est["markov_T"]
        self.assertEqual(len(t_mat), 4)
        for fila in t_mat:
            self.assertEqual(len(fila), 4)
            self.assertAlmostEqual(sum(fila), 1.0, places=6)
        self.assertEqual(t_mat[-1], [0.0, 0.0, 0.0, 1.0])
        self.assertAlmostEqual(sum(est["markov_v0"]), 1.0, places=6)
        self.assertAlmostEqual(sum(est["markov_vk"]), 1.0, places=6)

    def test_markov_proyeccion_serie_y_fundamental(self):
        fake = _fake_consultar_factory(self.hogares_mock, self.part_mock, self.egresos_mock)
        with patch("Matematicas.Conexion.consultar", side_effect=fake):
            est = Matematicas.obtener_estadisticas_bd(6)

        self.assertEqual(len(est["markov_serie"]), 7)
        self.assertAlmostEqual(sum(est["markov_proyeccion"]), sum(est["markov_conteo_v0"]), places=5)
        self.assertGreater(est["markov_proyeccion"][-1], est["markov_conteo_v0"][-1])

        n_mat = est["markov_N"]
        self.assertEqual(len(n_mat), 3)
        for i, fila in enumerate(n_mat):
            self.assertGreaterEqual(fila[i], 1.0)
            self.assertAlmostEqual(sum(fila), est["markov_t_esperado"][i], places=6)

    def test_obtener_estadisticas_bd_sin_datos(self):
        fake = _fake_consultar_factory((), (), (), activos_count=0)
        with patch("Matematicas.Conexion.consultar", side_effect=fake):
            est = Matematicas.obtener_estadisticas_bd(2)

        self.assertEqual(est["cap_total"], 0)
        self.assertEqual(est["ocu_total"], 0)
        self.assertEqual(est["disp_total"], 0)
        self.assertEqual(est["porc_ocupacion"], 0.0)
        self.assertEqual(est["markov_conteo_v0"], [0, 0, 0, 0])
        self.assertEqual(len(est["markov_serie"]), 3)

    def test_vista_matematicas_botones_y_sin_explicacion_facil(self):
        fake = _fake_consultar_factory(self.hogares_mock, self.part_mock, self.egresos_mock)
        root = tk.Tk()
        root.withdraw()
        try:
            with patch("Matematicas.Conexion.consultar", side_effect=fake):
                Matematicas.mostrar(root, al_volver=lambda: None)
                root.update_idletasks()

            widgets = _recolectar_widgets(root)
            botones_texto = [w.cget("text") for w in widgets if isinstance(w, tk.Button)]
            etiquetas_texto = [w.cget("text") for w in widgets if isinstance(w, tk.Label)]

            self.assertIn("ACTUALIZAR", botones_texto)
            self.assertIn("← PANEL INICIAL", botones_texto)
            self.assertIn("PROYECTAR", botones_texto)
            self.assertIn("EXPORTAR MATEMÁTICA (CSV)", botones_texto)
            self.assertIn("APARTADO MATEMÁTICO", etiquetas_texto)
            self.assertIn("CREACIÓN DE REPORTES:", etiquetas_texto)
            self.assertFalse(any("EXPLICACIÓN FÁCIL" in str(t).upper() for t in etiquetas_texto))
            self.assertFalse(hasattr(Matematicas, "describir_en_palabras_simples"))
        finally:
            root.destroy()

    def test_reportes_obtener_datos_matematicas(self):
        fake = _fake_consultar_factory(self.hogares_mock, self.part_mock, self.egresos_mock)
        with patch("Matematicas.Conexion.consultar", side_effect=fake):
            encabezados, filas, nombre_base = Reportes._obtener_datos_reporte("matematicas", 3)

        self.assertEqual(nombre_base, "reporte_matematicas")
        self.assertEqual(len(encabezados), 3)
        secciones = {fila[0] for fila in filas}
        self.assertIn("MATRIZ M1 (EDADES)", secciones)
        self.assertIn("MATRIZ C (CUPOS)", secciones)
        self.assertIn("MARKOV T", secciones)
        self.assertIn("MARKOV N (FUNDAMENTAL)", secciones)

    def test_reportes_exportar_csv_archivo(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_csv = os.path.join(tmpdir, "prueba.csv")
            with patch("Reportes.filedialog.asksaveasfilename", return_value=ruta_csv), \
                 patch("Reportes.messagebox.showinfo") as mock_info:
                resultado = Reportes.exportar_csv(
                    (["COL1", "COL2"], [["A", 1], ["B", 2]], "reporte_matematicas")
                )

            self.assertEqual(resultado, ruta_csv)
            self.assertTrue(os.path.exists(ruta_csv))
            mock_info.assert_called_once()
            with open(ruta_csv, "r", encoding="utf-8-sig", newline="") as f:
                leido = list(csv.reader(f))
            self.assertEqual(leido, [["COL1", "COL2"], ["A", "1"], ["B", "2"]])

    def test_parte_contable_muestra_proximamente(self):
        root = tk.Tk()
        root.withdraw()
        try:
            Parte_Contable.mostrar(root)
            root.update_idletasks()
            widgets = _recolectar_widgets(root)
            etiquetas = [w.cget("text") for w in widgets if isinstance(w, tk.Label)]
            self.assertIn("PARTE CONTABLE", etiquetas)
            self.assertIn("Próximamente", etiquetas)
        finally:
            root.destroy()

    def test_panel_inicial_encabezado_y_botones(self):
        root = tk.Tk()
        root.withdraw()
        try:
            with patch("Panel_Inicial.Conexion.consultar", return_value=((0,),)), \
                 patch("Panel_Inicial.calcular_estadisticas", return_value={
                     "m1": [], "c": [], "porc_rango": [0.0, 0.0, 0.0],
                     "porc_ocupacion": 0.0, "porc_disponible": 0.0,
                     "cap_total": 0, "ocu_total": 0, "disp_total": 0, "hogares": [],
                 }):
                Panel_Inicial.mostrar_resumen(root)
                root.update_idletasks()
            widgets = _recolectar_widgets(root)
            botones = [w.cget("text") for w in widgets if isinstance(w, tk.Button)]
            self.assertIn("ACTUALIZAR", botones)
            self.assertIn("VER ANÁLISIS MATEMÁTICO", botones)
            self.assertIn("REPORTES Y EXPORTAR", botones)
        finally:
            root.destroy()

    def test_centro_reportes_modal_vista_previa(self):
        root = tk.Tk()
        root.withdraw()
        try:
            filas_part = (
                ("6789012", "Juan Apaza", "M", date(2012, 5, 14), date(2020, 3, 1), 2, "Hogar Alegría", None),
                ("8901234", "Diego Ramos", "M", date(2005, 11, 23), date(2015, 1, 20), None, None, 1),
            )
            with patch("Reportes.Conexion.consultar", return_value=filas_part):
                Reportes.abrir_centro_reportes(root)
                root.update_idletasks()

            modales = [w for w in root.winfo_children() if isinstance(w, tk.Toplevel)]
            self.assertEqual(len(modales), 1)
            widgets = _recolectar_widgets(modales[0])
            botones = [w.cget("text") for w in widgets if isinstance(w, tk.Button)]
            etiquetas = [w.cget("text") for w in widgets if isinstance(w, tk.Label)]
            trees = [w for w in widgets if isinstance(w, ttk.Treeview)]

            self.assertIn("CENTRO DE REPORTES Y EXPORTACIÓN", etiquetas)
            self.assertIn("EXPORTAR CSV (EXCEL)", botones)
            self.assertIn("Total participantes mostrados: 2", etiquetas)
            self.assertEqual(len(trees), 1)
            self.assertEqual(len(trees[0].get_children()), 2)
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
