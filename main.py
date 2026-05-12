import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import math
import datetime
import os
import sys
import re
import warnings
from tkinter import filedialog
from fpdf import FPDF
from PIL import ImageGrab
warnings.filterwarnings("ignore", category=DeprecationWarning)
# --- CONFIGURACION DE COLORES ---
COLOR_FONDO = "#F4F7F9"
COLOR_PANEL = "#ffffff"
COLOR_HEADER = "#1B2631"
COLOR_TEXT_H = "#ffffff"
COLOR_ACCION = "#2E86C1"
COLOR_ACCION_HOVER = "#21618C"
COLOR_TEXTO = "#283747"
COLOR_COTA = "#CB4335"

def ruta_recurso(ruta):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, ruta)
# Colores Suelo
COLOR_SUELO_TALON = "#AED6F1"
COLOR_SUELO_PUNTA = "#85C1E9"
COLOR_RELLENO_INC = "#D6EAF8"
# Colores Tablas
COLOR_TOTAL = "#F1C40F"
COLOR_DESEST = "#E6B0AA"
# Colores Estado
COLOR_CUMPLE = "#A9DFBF"
COLOR_NOCUMPLE = "#F5B7B1"

# --- CLASE SPLASH SCREEN ---
class SplashScreen:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        w, h = 600, 350
        ws, hs = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (ws / 2) - (w / 2), (hs / 2) - (h / 2)
        self.root.geometry(f"{w}x{h}+{int(x)}+{int(y)}")

        self.frame = tk.Frame(self.root, bg=COLOR_HEADER, highlightbackground="black", highlightthickness=1)
        self.frame.pack(fill="both", expand=True)

        tk.Label(self.frame, text="SOFTWARE DE DISEÑO DE\nMUROS DE CONTENCIÓN",
                 font=("Helvetica", 22, "bold"), fg="white", bg=COLOR_HEADER, pady=80).pack()

        tk.Label(self.frame, text="Rojas Mateo\nSari Felipe",
                 font=("Helvetica", 11, "italic"), fg="#bdc3c7", bg=COLOR_HEADER, padx=20, pady=20).pack(side="bottom",
                                                                                                         anchor="se")


# --- CLASE PRINCIPAL ---
class Programa:
    def __init__(self, root):
        self.root = root
        self.root.title("Diseño de Muros de Contención")

        try:
            self.root.state('zoomed')
        except:
            self.root.attributes('-fullscreen', False)
        self.centrar_ventana(1280, 720)

        self.contenedor = tk.Frame(self.root, bg=COLOR_FONDO)
        self.contenedor.pack(fill="both", expand=True)

        self.tipo_muro_actual = "Gravedad"
        self.datos_geo = {}
        self.datos_suelo = {}
        self.res_diseno = {}
        self.res_fuerzas = {}
        self._volver_pestana_anterior = None

        self.res_fuerzas_gaviones = []  

        self.mostrar_menu_principal()

    def centrar_ventana(self, w, h):
        ws, hs = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        w_final = min(w, ws - 50)
        h_final = min(h, hs - 80)
        x = (ws / 2) - (w_final / 2)
        y = (hs / 2) - (h_final / 2)
        self.root.geometry(f"{int(w_final)}x{int(h_final)}+{int(x)}+{int(y)}")

    def cargar_imagen(self, ruta, w, h):
        try:
            return ImageTk.PhotoImage(Image.open(ruta_recurso(ruta)).resize((w, h)))
        except:
            return None

    def _separar_campo_ingreso(self, texto, key):
        unidad = "-"
        nombre = texto
        variable = key
        m_unidad = re.search(r"\[([^\]]+)\]\s*$", nombre)
        if m_unidad:
            unidad = m_unidad.group(1)
            nombre = nombre[:m_unidad.start()].strip()
        m_var = re.search(r"\(([^()]*)\)\s*$", nombre)
        if m_var:
            variable = m_var.group(1).strip()
            nombre = nombre[:m_var.start()].strip()
        else:
            variables = {
                "fc": "f'c", "fy": "fy", "Ec": "Ec", "Es": "Es", "rp": "rp", "rz": "rz",
                "b_diseno": "b", "phi_f": "ϕf", "phi_v": "ϕv", "beta_1": "β1", "gamma_e": "γe"
            }
            variable = variables.get(key, key)
        return nombre, variable, unidad

    def crear_tabla_ingreso(self, parent, campos, destino, datos_guardados, row_start=0, col_span=4,
                            padx=8, pady=3, on_change=None, readonly_keys=None, anchos=None, sticky="nsew"):
        readonly_keys = set(readonly_keys or [])
        f_tabla = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
        f_tabla.grid(row=row_start, column=0, columnspan=col_span, sticky=sticky, padx=padx, pady=pady)
        anchos = anchos or [23, 8, 10, 9]
        cabeceras = [("Nombre", anchos[0]), ("Variable", anchos[1]), ("Dato", anchos[2]), ("Unidad", anchos[3])]
        for j, (titulo, ancho) in enumerate(cabeceras):
            tk.Label(f_tabla, text=titulo, font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50",
                     width=ancho, pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
            f_tabla.grid_columnconfigure(j, weight=1)
        for i, campo in enumerate(campos, start=1):
            if len(campo) == 4:
                txt, key, val_def, editable = campo
            else:
                txt, key, val_def = campo
                editable = key not in readonly_keys
            nombre, variable, unidad = self._separar_campo_ingreso(txt, key)
            bg_c = "#FFFFFF" if i % 2 else "#F8F9FA"
            tk.Label(f_tabla, text=nombre, font=("Arial", 8), bg=bg_c, fg=COLOR_TEXTO,
                     anchor="w", pady=5).grid(row=i, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_tabla, text=f"{variable}:", font=("Arial", 8, "bold"), bg=bg_c, fg="#2C3E50",
                     pady=5).grid(row=i, column=1, sticky="nsew", padx=1, pady=1)
            celda_dato = tk.Frame(f_tabla, bg=bg_c)
            celda_dato.grid(row=i, column=2, sticky="nsew", padx=1, pady=1)
            e = ttk.Entry(celda_dato, width=10, justify="center")
            e.insert(0, datos_guardados.get(key, val_def))
            if not editable:
                e.config(state="readonly")
            e.pack(fill="x", padx=5, pady=3)
            tk.Label(f_tabla, text=unidad, font=("Arial", 8, "italic"), bg=bg_c, fg="#2980B9",
                     pady=5).grid(row=i, column=3, sticky="nsew", padx=1, pady=1)
            destino[key] = e
            if on_change and key in on_change:
                e.bind("<KeyRelease>", on_change[key])
        return row_start + len(campos) + 1

    def limpiar_contenedor(self):
        for widget in self.contenedor.winfo_children():
            widget.destroy()

    def guardar_datos_geometria(self):
        if hasattr(self, "panel_grafico") and hasattr(self, "combo_vista"):
            try:
                self.dibujar_esquema(self.tipo_muro_actual)
            except Exception:
                pass
        for key, entry in getattr(self, "entradas_dim", {}).items():
            self.datos_geo[key] = entry.get()
        for key, entry in getattr(self, "entradas_tec", {}).items():
            self.datos_suelo[key] = entry.get()
        self._actualizar_heq_automatico()
        if "Gavion" in self.tipo_muro_actual:
            self.datos_suelo["c_e"] = "0"
        if hasattr(self, "labels_coef"):
            self.auto_calcular_coeficientes()

    def refrescar_calculos_desde_geometria(self):
        try:
            if "Gavion" in self.tipo_muro_actual:
                self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
                self._actualizar_sismo_gaviones_en_resultados()
        except Exception:
            pass

    def ir_a_geometria_desde(self, callback):
        self._volver_pestana_anterior = callback
        self.ir_a_dimensiones(self.tipo_muro_actual)

    def volver_a_pestana_anterior(self):
        callback = self._volver_pestana_anterior
        self.guardar_datos_geometria()
        self.refrescar_calculos_desde_geometria()
        self._volver_pestana_anterior = None
        if callback:
            callback()
        else:
            self.ir_a_fuerzas_estabilizantes()

    # ==========================================
    # 1. MENÚ PRINCIPAL
    # ==========================================
    def mostrar_menu_principal(self):
        self.limpiar_contenedor()

        self.datos_geo.clear()
        self.datos_suelo.clear()
        self.res_diseno.clear()
        self.res_fuerzas.clear()
        self.res_fuerzas_gaviones.clear()
        self._volver_pestana_anterior = None

        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=100)
        header.pack(fill="x")

        tk.Label(header, text="MÓDULO DE DISEÑO", font=("Helvetica", 10, "bold"), bg=COLOR_HEADER,
                 fg=COLOR_ACCION).pack(pady=(20, 0))
        tk.Label(header, text="SOFTWARE DE DISEÑO DE MUROS", font=("Helvetica", 20, "bold"), bg=COLOR_HEADER,
                 fg="white").pack(pady=(0, 20))

        cuerpo = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        cuerpo.pack(expand=True, fill="both")

        grid = tk.Frame(cuerpo, bg=COLOR_FONDO)
        grid.place(relx=0.5, rely=0.45, anchor="center")

        self.img1 = self.cargar_imagen("muro1.png", 260, 180)
        self.img2 = self.cargar_imagen("muro3.png", 260, 180)
        self.img3 = self.cargar_imagen("muro2.png", 260, 180)

        opciones = [
            ("Muro a Gravedad", "Gravedad", self.img1,
             "Estructura masiva que utiliza su\npropio peso para resistir el empuje.",
             lambda: self.ir_a_dimensiones("Gravedad")),
            ("Muro Pantalla", "Pantalla", self.img2,
             "Estructura de hormigón armado para\ncontención y prevención de erosión.",
             lambda: self.ir_a_dimensiones("Voladizo")),
            ("Muro a Gaviones", "Gaviones", self.img3,
             "Estructura flexible y permeable de\ncajas de malla rellenas de piedra.",
             lambda: self.ir_a_dimensiones("Gaviones"))
        ]

        for i, (txt, tipo, img, desc, cmd) in enumerate(opciones):
            card_border = tk.Frame(grid, bg="#D5DBDB", padx=1, pady=1)
            card_border.grid(row=0, column=i, padx=30)

            card = tk.Frame(card_border, bg=COLOR_PANEL, padx=25, pady=30)
            card.pack(fill="both", expand=True)

            lbl_img = tk.Label(card, image=img, bg=COLOR_PANEL)
            lbl_img.pack(pady=(0, 20))

            lbl_tit = tk.Label(card, text=txt, font=("Helvetica", 16, "bold"), bg=COLOR_PANEL, fg=COLOR_TEXTO)
            lbl_tit.pack()

            lbl_desc = tk.Label(card, text=desc, font=("Helvetica", 10), bg=COLOR_PANEL, fg="#5D6D7E", justify="center")
            lbl_desc.pack(pady=(10, 25))

            btn = tk.Button(card, text="ABRIR MÓDULO", command=cmd, bg=COLOR_ACCION, fg="white",
                            font=("Helvetica", 10, "bold"), relief="flat", activebackground=COLOR_ACCION_HOVER,
                            activeforeground="white", padx=20, pady=15, cursor="hand2")
            btn.pack(fill="x")

            def on_enter(e, border=card_border, b=btn):
                border.config(bg=COLOR_ACCION)
                b.config(bg=COLOR_ACCION_HOVER)

            def on_leave(e, border=card_border, b=btn):
                border.config(bg="#D5DBDB")
                b.config(bg=COLOR_ACCION)

            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)
            lbl_img.bind("<Enter>", on_enter)
            lbl_tit.bind("<Enter>", on_enter)
            lbl_desc.bind("<Enter>", on_enter)

        footer = tk.Frame(self.contenedor, bg="white", height=40)
        footer.pack(side="bottom", fill="x")
        linea = tk.Frame(footer, bg="#EBEDEF", height=1)
        linea.pack(fill="x", side="top")

        tk.Label(footer, text="Desarrollado por: Rojas Mateo & Sari Felipe", font=("Helvetica", 9), bg="white",
                 fg="#AEB6BF").pack(pady=10)
# ==========================================
    # 3. PANTALLA DE DIMENSIONES (GEOMETRÍA)
    # ==========================================
    def ir_a_dimensiones(self, tipo_muro):
        self.limpiar_contenedor()
        self.tipo_muro_actual = tipo_muro

        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")

        titulo_str = "DISEÑO A GAVIONES" if "Gavion" in tipo_muro else f"DISEÑO: MURO {tipo_muro.upper()}"
        tk.Label(header, text="MÓDULO DE INGRESO DE DATOS", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER,
                 fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text=titulo_str, font=("Helvetica", 18, "bold"), bg=COLOR_HEADER, fg="white").pack(
            pady=(0, 15))

        cuerpo = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        cuerpo.pack(fill="both", expand=True, padx=15, pady=15)

        panel_inputs_wrap = tk.Frame(cuerpo, bg=COLOR_FONDO)
        panel_inputs_wrap.pack(side="left", fill="y", padx=5)
        canvas_inputs = tk.Canvas(panel_inputs_wrap, bg=COLOR_FONDO, highlightthickness=0, width=455)
        scroll_inputs = tk.Scrollbar(panel_inputs_wrap, orient="vertical", command=canvas_inputs.yview)
        panel_inputs = tk.Frame(canvas_inputs, bg=COLOR_FONDO)
        canvas_inputs.create_window((0, 0), window=panel_inputs, anchor="nw")
        panel_inputs.bind(
            "<Configure>",
            lambda e: canvas_inputs.configure(scrollregion=canvas_inputs.bbox("all"))
        )
        canvas_inputs.configure(yscrollcommand=scroll_inputs.set)
        canvas_inputs.pack(side="left", fill="y", expand=False)
        scroll_inputs.pack(side="right", fill="y")

        def _rueda_ingreso(event):
            canvas_inputs.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas_inputs.bind("<Enter>", lambda e: canvas_inputs.bind_all("<MouseWheel>", _rueda_ingreso))
        canvas_inputs.bind("<Leave>", lambda e: canvas_inputs.unbind_all("<MouseWheel>"))

        col_geo = tk.LabelFrame(panel_inputs, text=" Geometría del Muro ", bg=COLOR_PANEL,
                                font=("Helvetica", 10, "bold"), fg=COLOR_TEXTO)
        col_geo.pack(side="top", fill="x", padx=5, pady=(0, 8))

        if "Gavion" in tipo_muro:
            campos_geo = [
                ("Altura Total (H) [m]", "H", "6"), ("Base Total (B) [m]", "B_total", "11.00"),
                ("Ancho del Gavión (bg) [m]", "b_g", "1.0"), ("Alto del Gavión (hg) [m]", "h_g", "1.0"),
                ("# Gaviones Centro (#gc)", "n_gc", "1"), ("# Gaviones Izquierda - Punta (#gi)", "n_gi", "5"),
                ("Dif. Altura Izq. Punta (hgi) [m]", "h_gi", "1.0"), ("# Gaviones Derecha - Talón (#gd)", "n_gd", "5"),
                ("Dif. Altura Der. Talón (hgd) [m]", "h_gd", "1.0"), ("Inclinación Relleno (α) [°]", "alpha", "10.0"),
                ("Longitud Muro 3D (L) [m]", "L_muro", "1.0")
            ]
        elif tipo_muro == "Voladizo":
            campos_geo = [
                ("Altura Pantalla (H) [m]", "H", "6.00"), ("Base Total (B) [m]", "B", "6.80"),
                ("Espesor Base (eb) [m]", "eb", "1.20"), ("Longitud Punta (bp) [m]", "bp", "1.00"),
                ("Longitud Corona (ec) [m]", "ec", "0.30"), ("Base Pantalla Frontal (b1) [m]", "b1", "0.50"),
                ("Longitud Espolón (be) [m]", "be", "0.00"), ("Longitud Talón (bt) [m]", "bt", "5.00"),
                ("Ángulo Inclinación (α) [°]", "alpha", "10.00"), ("Longitud Muro 3D (L) [m]", "L_muro", "1.0")
            ]
        else:
            campos_geo = [
                ("Altura Pantalla (H) [m]", "H", "6.00"), ("Base Total (B) [m]", "B", "6.80"),
                ("Espesor Base (eb) [m]", "eb", "1.20"), ("Longitud Punta (bp) [m]", "bp", "1.00"),
                ("Longitud Corona (ec) [m]", "ec", "0.30"), ("Base Pantalla Frontal (b1) [m]", "b1", "0.50"),
                ("Longitud Espolón (be) [m]", "be", "0.00"), ("Longitud Talón (bt) [m]", "bt", "5.00"),
                ("Ángulo Inclinación (α) [°]", "alpha", "10.00"), ("Longitud Muro 3D (L) [m]", "L_muro", "1.0")
            ]

        self.entradas_dim = {}
        readonly_geo = {"bt", "B_total"}
        if tipo_muro == "Voladizo":
            readonly_geo.add("be")
        fin_geo = self.crear_tabla_ingreso(
            col_geo, campos_geo, self.entradas_dim, self.datos_geo, row_start=0,
            on_change={"H": self.auto_calcular_coeficientes, "alpha": self.auto_calcular_coeficientes},
            readonly_keys=readonly_geo
        )

        tk.Button(col_geo, text="ACTUALIZAR MODELO", bg=COLOR_ACCION, fg="white", font=("Helvetica", 9, "bold"),
                  command=lambda: self.dibujar_esquema(tipo_muro), relief="flat", cursor="hand2", pady=5).grid(
            row=fin_geo, column=0, columnspan=4, pady=15, sticky="we", padx=10)

        col_suelo = tk.LabelFrame(panel_inputs, text=" Parámetros Técnicos ", bg=COLOR_PANEL,
                                  font=("Helvetica", 10, "bold"), fg=COLOR_TEXTO)
        col_suelo.pack(side="top", fill="x", padx=5, pady=(0, 8))

        row_idx = 0
        tk.Label(col_suelo, text="Datos para Análisis Estático", font=("Helvetica", 10, "bold"), fg=COLOR_ACCION,
                 bg=COLOR_PANEL).grid(row=row_idx, column=0, columnspan=4, pady=(10, 5))
        row_idx += 1

        if "Gavion" in tipo_muro:
            campos_suelo = [
                ("Densidad Gaviones (ρ) [kN/m³]", "rho_muro", "23.58"), ("Densidad Fund. (ρF) [kN/m³]", "rho_f", "19.00"),
                ("Fricción Fund. (φF) [°]", "phi_f", "20.00"), ("Cohesión Fund. (c) [kN/m²]", "c_f", "40.00"),
                ("Densidad Empuje (ρE) [kN/m³]", "rho_e", "18.00"), ("Fricción Empuje (φE) [°]", "phi_e", "30.00"),
                ("Altura Carga Viva (heq) [m]", "heq", "0.6096"), ("Presión admisible (qu) [kgf/cm²]", "qu", "8.0"),
                ("Factor reducción (ϕqu)", "phi_qu", "0.65"), ("Profundidad desplante (D) [m]", "d_desplante", "1.5"),
                ("Coeficiente fricción gavión-gavión (ug)", "ug", "0.80")
            ]
        else:
            campos_suelo = [
                ("Densidad Muro (ρ) [kN/m³]", "rho_muro", "23.58"), ("Densidad Fund. (ρF) [kN/m³]", "rho_f", "19.00"),
                ("Fricción Fund. (φF) [°]", "phi_f", "20.00"), ("Cohesión Fund. (cF) [kN/m²]", "c_f", "40.00"),
                ("Densidad Empuje (ρE) [kN/m³]", "rho_e", "18.00"), ("Fricción Empuje (φE) [°]", "phi_e", "30.00"),
                ("Cohesión Empuje (cE) [kN/m²]", "c_e", "0"), ("Altura Carga Viva (heq) [m]", "heq", "0.6096"),
                ("Presión admisible (qu) [kgf/cm²]", "qu", "7.5"), ("Factor reducción (ϕqu)", "phi_qu", "0.65"),
                ("Profundidad desplante (D) [m]", "d_desplante", "1.7")
            ]

        self.entradas_tec = {}
        readonly_tec = set()
        row_idx = self.crear_tabla_ingreso(
            col_suelo, campos_suelo, self.entradas_tec, self.datos_suelo, row_start=row_idx,
            on_change={"phi_e": self.auto_calcular_coeficientes, "phi_f": self.auto_calcular_coeficientes},
            readonly_keys=readonly_tec
        )

        sep1 = tk.Frame(col_suelo, height=1, bg="#D5DBDB")
        sep1.grid(row=row_idx, column=0, columnspan=4, sticky="we", pady=5, padx=10)
        row_idx += 1

        tk.Label(col_suelo, text="Datos para Análisis Sísmico", font=("Helvetica", 10, "bold"), fg=COLOR_ACCION,
                 bg=COLOR_PANEL).grid(row=row_idx, column=0, columnspan=4, pady=(5, 5))
        row_idx += 1

        campos_sismo = [("Aceleración roca (z) [g]", "z", "0.25"), ("Factor amplificación (Fa)", "Fa", "1.0"),
                        ("Factor reducción (R)", "Rsismo", "1.0")]
        row_idx = self.crear_tabla_ingreso(
            col_suelo, campos_sismo, self.entradas_tec, self.datos_suelo, row_start=row_idx
        )
        self._actualizar_heq_automatico()

        sep2 = tk.Frame(col_suelo, height=1, bg="#D5DBDB")
        sep2.grid(row=row_idx, column=0, columnspan=4, sticky="we", pady=5, padx=10)
        row_idx += 1

        tk.Label(col_suelo, text="Coeficientes Calculados", font=("Helvetica", 10, "bold"), fg=COLOR_ACCION,
                 bg=COLOR_PANEL).grid(row=row_idx, column=0, columnspan=4, pady=(5, 2))
        row_idx += 1

        f_coefs = tk.Frame(col_suelo, bg=COLOR_PANEL)
        f_coefs.grid(row=row_idx, column=0, columnspan=4, pady=5)

        self.labels_coef = {}
        for j, key in enumerate(["ka", "kp", "kpf", "u"]):
            tk.Label(f_coefs, text=f"{key.upper()}:", font=("Arial", 9, "bold"), bg=COLOR_PANEL, fg=COLOR_TEXTO).grid(
                row=j // 2, column=(j % 2) * 2, padx=5, pady=2, sticky="e")
            lbl_val = tk.Label(f_coefs, text="0.0000", font=("Arial", 10, "bold"), bg=COLOR_PANEL, fg=COLOR_COTA,
                               width=6)
            lbl_val.grid(row=j // 2, column=(j % 2) * 2 + 1, padx=5, pady=2, sticky="w")
            self.labels_coef[key] = lbl_val

        panel_der = tk.Frame(cuerpo, bg=COLOR_PANEL, relief="sunken", bd=1)
        panel_der.pack(side="right", fill="both", expand=True, padx=(10, 0))

        f_vista = tk.Frame(panel_der, bg=COLOR_PANEL)
        f_vista.pack(fill="x", pady=5, padx=10)
        tk.Label(f_vista, text="Modo de Visualización:", bg=COLOR_PANEL, font=("Arial", 9, "bold")).pack(side="left")
        self.combo_vista = ttk.Combobox(f_vista, values=["Vista 3D", "Vista 2D (Acotada)"], state="readonly", width=20)
        self.combo_vista.current(0)
        self.combo_vista.pack(side="left", padx=10)
        self.combo_vista.bind("<<ComboboxSelected>>", lambda e: self.dibujar_esquema(tipo_muro))

        self.panel_grafico = tk.Frame(panel_der, bg="#fdfdfd")
        self.panel_grafico.pack(expand=True, fill="both")

        botones = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        botones.pack(side="bottom", fill="x", pady=10, padx=20)
        tk.Button(botones, text="< MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#7f8c8d", fg="white",
                  font=("Helvetica", 10, "bold"), width=18, relief="flat", cursor="hand2").pack(side="left")
        if self._volver_pestana_anterior:
            tk.Button(
                botones,
                text="VOLVER A PESTAÑA ANTERIOR",
                command=self.volver_a_pestana_anterior,
                bg="#27AE60",
                fg="white",
                font=("Helvetica", 10, "bold"),
                width=28,
                relief="flat",
                cursor="hand2"
            ).pack(side="right", padx=(10, 0))
        tk.Button(botones, text="CALCULAR ESTABILIDAD >", bg=COLOR_ACCION, fg="white", font=("Helvetica", 10, "bold"),
                  width=25, command=self.guardar_y_ir_estabilidad, relief="flat", cursor="hand2").pack(side="right")

        self.auto_calcular_coeficientes()
        self.dibujar_esquema(tipo_muro)

    def auto_calcular_coeficientes(self, event=None):
        self._actualizar_heq_automatico()
        try:
            phi_e = float(self.entradas_tec["phi_e"].get())
            phi_f = float(self.entradas_tec["phi_f"].get())
            alpha = float(self.entradas_dim["alpha"].get()) if "alpha" in self.entradas_dim else 0.0

            import math
            rad_alpha = math.radians(alpha)
            rad_phi = math.radians(phi_e)
            cos_a = math.cos(rad_alpha)
            cos_p = math.cos(rad_phi)

            val_raiz = (cos_a ** 2) - (cos_p ** 2)
            raiz = math.sqrt(val_raiz) if val_raiz > 0 else 0

            ka = cos_a * ((cos_a - raiz) / (cos_a + raiz)) if (cos_a + raiz) != 0 else 0.0
            kp = cos_a * ((cos_a + raiz) / (cos_a - raiz)) if (cos_a - raiz) != 0 else 0.0
            kpf = math.tan(math.radians(45 + phi_f / 2)) ** 2

            u_val = math.tan((2 / 3) * math.radians(phi_f))

            ka_r = self._redondear_half_up(ka, 4)
            kp_r = self._redondear_half_up(kp, 4)
            kpf_r = self._redondear_half_up(kpf, 4)
            u_r = self._redondear_half_up(u_val, 4)

            self.labels_coef["ka"].config(text=f"{ka_r:.4f}")
            self.labels_coef["kp"].config(text=f"{kp_r:.4f}")
            self.labels_coef["kpf"].config(text=f"{kpf_r:.4f}")
            self.labels_coef["u"].config(text=f"{u_r:.4f}")

            self.datos_suelo["ka"] = f"{ka_r:.4f}"
            self.datos_suelo["kp"] = f"{kp_r:.4f}"
            self.datos_suelo["kpf"] = f"{kpf_r:.4f}"
            self.datos_suelo["u"] = f"{u_r:.4f}"
            self.datos_suelo["mu"] = f"{u_r:.4f}"
        except ValueError:
            pass

    def _calcular_heq_desde_altura(self, altura_m=None):
        try:
            if altura_m is None:
                altura_fuente = self.datos_geo.get("H", 0.0)
                entry_h = getattr(self, "entradas_dim", {}).get("H")
                if entry_h is not None:
                    try:
                        if int(entry_h.winfo_exists()) == 1:
                            altura_fuente = entry_h.get()
                    except tk.TclError:
                        pass
                altura_m = float(altura_fuente)
            else:
                altura_m = float(altura_m)
        except (TypeError, ValueError, tk.TclError):
            altura_m = 0.0

        altura_ft = altura_m / 0.3048 if altura_m > 0 else 0.0
        if altura_ft <= 5.0:
            heq_ft = 4.0
        elif altura_ft < 20.0:
            heq_ft = 3.0
        else:
            heq_ft = 2.0

        return self._redondear_half_up(heq_ft * 0.3048, 4)

    def _actualizar_heq_automatico(self):
        heq = self._calcular_heq_desde_altura()
        heq_txt = f"{heq:.4f}"
        self.datos_suelo["heq"] = heq_txt

        entry = getattr(self, "entradas_tec", {}).get("heq")
        if entry is not None:
            try:
                era_readonly = str(entry.cget("state")) == "readonly"
                if era_readonly:
                    entry.config(state="normal")
                entry.delete(0, tk.END)
                entry.insert(0, heq_txt)
                if era_readonly:
                    entry.config(state="readonly")
            except Exception:
                pass

        return heq

    def _redondear_half_up(self, valor, decimales=4):
        from decimal import Decimal, ROUND_HALF_UP

        patron = "0." + ("0" * decimales)
        return float(Decimal(str(valor)).quantize(Decimal(patron), rounding=ROUND_HALF_UP))

    def _calcular_ka_desde_datos(self):
        import math

        phi_e = float(self.datos_suelo["phi_e"])
        alpha = float(self.datos_geo["alpha"]) if "alpha" in self.datos_geo else 0.0

        rad_alpha = math.radians(alpha)
        rad_phi = math.radians(phi_e)
        cos_a = math.cos(rad_alpha)
        cos_p = math.cos(rad_phi)

        val_raiz = (cos_a ** 2) - (cos_p ** 2)
        raiz = math.sqrt(val_raiz) if val_raiz > 0 else 0.0

        ka = cos_a * ((cos_a - raiz) / (cos_a + raiz)) if (cos_a + raiz) != 0 else 0.0
        return self._redondear_half_up(ka, 4)

    def guardar_y_ir_estabilidad(self):
        for key, entry in self.entradas_dim.items():
            self.datos_geo[key] = entry.get()
        for key, entry in self.entradas_tec.items():
            self.datos_suelo[key] = entry.get()
        self._actualizar_heq_automatico()

        if "Gavion" in self.tipo_muro_actual:
            self.datos_suelo["c_e"] = "0"

        self.auto_calcular_coeficientes()
        self.ir_a_fuerzas_estabilizantes()

    def d_cota(self, x1, y1, x2, y2, texto, offset=30, eje="x", color_custom=None):
        color = color_custom if color_custom else COLOR_COTA
        font = ("Arial", 8, "bold")
        if eje == "x":
            y = y1 + offset
            self.canvas.create_line(x1, y, x2, y, fill=color, arrow=tk.BOTH)
            self.canvas.create_line(x1, y1, x1, y, fill=color, dash=(2, 2))
            self.canvas.create_line(x2, y2, x2, y, fill=color, dash=(2, 2))
            xm = (x1 + x2) / 2
            self.canvas.create_text(xm, y + 10, text=texto, fill=color, font=font)
        elif eje == "y":
            x = x1 - offset
            self.canvas.create_line(x, y1, x, y2, fill=color, arrow=tk.BOTH)
            self.canvas.create_line(x1, y1, x, y1, fill=color, dash=(2, 2))
            self.canvas.create_line(x2, y2, x, y2, fill=color, dash=(2, 2))
            ym = (y1 + y2) / 2
            self.canvas.create_text(x - 20, ym, text=texto, fill=color, font=font)

    def dibujar_esquema(self, tipo):
        modo = self.combo_vista.get()

        for w in self.panel_grafico.winfo_children():
            w.destroy()

        self.panel_grafico.update_idletasks()
        w_can = self.panel_grafico.winfo_width()
        h_can = self.panel_grafico.winfo_height()
        if w_can <= 1: w_can = 500
        if h_can <= 1: h_can = 450

        if modo == "Vista 3D":
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from mpl_toolkits.mplot3d.art3d import Poly3DCollection
            import math

            fig = plt.figure(figsize=(5, 4.5), dpi=100)
            fig.patch.set_facecolor('#fdfdfd')
            ax = fig.add_subplot(111, projection='3d')
            ax.set_facecolor('#fdfdfd')
            ax.axis('off')

            try:
                L_val = float(self.entradas_dim["L_muro"].get()) if "L_muro" in self.entradas_dim else 10.0
            except:
                L_val = 10.0

            def draw_prism(profile_pts, color):
                front = [(x, 0, z) for x, z in profile_pts]
                back = [(x, L_val, z) for x, z in profile_pts]
                faces = [front, back]
                for i in range(len(profile_pts)):
                    p1 = front[i]
                    p2 = front[(i + 1) % len(profile_pts)]
                    p3 = back[(i + 1) % len(profile_pts)]
                    p4 = back[i]
                    faces.append([p1, p2, p3, p4])
                poly = Poly3DCollection(faces, facecolors=color, linewidths=0.5, edgecolors='black', alpha=0.9)
                ax.add_collection3d(poly)

            max_x = 5.0
            max_z = 5.0

            try:
                val_alpha = float(self.entradas_dim["alpha"].get()) if "alpha" in self.entradas_dim else 0.0
                val_D = float(self.entradas_tec["d_desplante"].get()) if "d_desplante" in self.entradas_tec else 1.7
            except:
                val_alpha = 0.0
                val_D = 1.7

            color_concreto = '#bdc3c7'
            color_suelo = '#C19A6B'
            color_gavion = '#95a5a6'

            try:
                if "Gavion" in tipo:
                    val_H = float(self.entradas_dim["H"].get())
                    val_hg = float(self.entradas_dim["h_g"].get())
                    val_bg = float(self.entradas_dim["b_g"].get())
                    n_gc = int(self.entradas_dim["n_gc"].get())
                    n_gi = int(self.entradas_dim["n_gi"].get())
                    val_hgi = float(self.entradas_dim["h_gi"].get())
                    n_gd = int(self.entradas_dim["n_gd"].get())
                    val_hgd = float(self.entradas_dim["h_gd"].get())

                    h_cols = []
                    for i in range(n_gi): h_cols.append(max(val_H - (n_gi - i) * val_hgi, val_hg))
                    for i in range(n_gc): h_cols.append(val_H)
                    for i in range(n_gd): h_cols.append(max(val_H - (i + 1) * val_hgd, val_hg))

                    val_B_total = len(h_cols) * val_bg
                    self.entradas_dim["B_total"].config(state="normal")
                    self.entradas_dim["B_total"].delete(0, tk.END)
                    self.entradas_dim["B_total"].insert(0, f"{val_B_total:.2f}")
                    self.entradas_dim["B_total"].config(state="readonly")

                    max_x = val_B_total
                    max_z = val_H

                    for c, h in enumerate(h_cols):
                        num_blocks = int(h / val_hg)
                        for b in range(num_blocks):
                            pts = [(c * val_bg, b * val_hg), ((c + 1) * val_bg, b * val_hg),
                                   ((c + 1) * val_bg, (b + 1) * val_hg), (c * val_bg, (b + 1) * val_hg)]
                            draw_prism(pts, color_gavion)

                    draw_prism([(-val_B_total * 0.3, 0), (0, 0), (0, val_hg / 2.0), (-val_B_total * 0.3, val_hg / 2.0)],
                               color_suelo)

                    max_h = max(h_cols) if h_cols else val_H
                    max_right_idx = len(h_cols) - 1
                    for i in range(len(h_cols) - 1, -1, -1):
                        if h_cols[i] == max_h:
                            max_right_idx = i
                            break

                    x_start_der = (max_right_idx + 1) * val_bg
                    h_inc = 0.0
                    if val_alpha > 0:
                        ancho_relleno = val_B_total * 1.3 - x_start_der
                        if ancho_relleno > 0:
                            h_inc = ancho_relleno * math.tan(math.radians(val_alpha))

                    pts_suelo_der = []
                    pts_suelo_der.append((val_B_total * 1.3, max_h + h_inc))
                    pts_suelo_der.append((x_start_der, max_h))

                    for c in range(max_right_idx + 1, len(h_cols)):
                        pts_suelo_der.append((c * val_bg, h_cols[c]))
                        pts_suelo_der.append(((c + 1) * val_bg, h_cols[c]))

                    pts_suelo_der.append((val_B_total, 0))
                    pts_suelo_der.append((val_B_total * 1.3, 0))

                    draw_prism(pts_suelo_der, color_suelo)

                else:
                    val_H = float(self.entradas_dim["H"].get())
                    val_B = float(self.entradas_dim["B"].get())
                    val_eb = float(self.entradas_dim["eb"].get())
                    val_bp = float(self.entradas_dim["bp"].get())
                    val_be = float(self.entradas_dim["be"].get())
                    val_b1 = float(self.entradas_dim["b1"].get())
                    val_ec = float(self.entradas_dim["ec"].get())

                    max_x = val_B
                    max_z = val_eb + val_H

                    pts_base = [(0, 0), (val_B, 0), (val_B, val_eb), (0, val_eb)]
                    draw_prism(pts_base, color_concreto)

                    if tipo == "Gravedad":
                        val_bt = val_B - val_bp - (val_b1 + val_ec + val_be)
                        self.entradas_dim["bt"].config(state="normal")
                        self.entradas_dim["bt"].delete(0, tk.END)
                        self.entradas_dim["bt"].insert(0, f"{val_bt:.2f}")
                        self.entradas_dim["bt"].config(state="readonly")

                        x_back_bottom = val_bp + val_b1 + val_ec + val_be
                        x_back_top = val_bp + val_b1 + val_ec

                        pts_tallo = [(val_bp, val_eb), (x_back_bottom, val_eb), (x_back_top, val_eb + val_H),
                                     (val_bp + val_b1, val_eb + val_H)]
                        draw_prism(pts_tallo, color_concreto)

                        if val_bt > 0:
                            pts_talon = [(x_back_bottom, val_eb), (val_B, val_eb), (val_B, val_eb + val_H),
                                         (x_back_top, val_eb + val_H)]
                            draw_prism(pts_talon, color_suelo)

                    elif tipo == "Voladizo":
                        val_bt = val_B - val_bp - (val_b1 + val_ec)
                        self.entradas_dim["bt"].config(state="normal")
                        self.entradas_dim["bt"].delete(0, tk.END)
                        self.entradas_dim["bt"].insert(0, f"{val_bt:.2f}")
                        self.entradas_dim["bt"].config(state="readonly")

                        x_back = val_bp + val_b1 + val_ec

                        pts_tallo = [(val_bp, val_eb), (x_back, val_eb), (x_back, val_eb + val_H),
                                     (val_bp + val_b1, val_eb + val_H)]
                        draw_prism(pts_tallo, color_concreto)

                        if val_bt > 0:
                            pts_talon = [(x_back, val_eb), (val_B, val_eb), (val_B, val_eb + val_H),
                                         (x_back, val_eb + val_H)]
                            draw_prism(pts_talon, color_suelo)

                    if val_D > val_eb:
                        pts_punta = [(0, val_eb), (val_bp, val_eb), (val_bp, val_D), (0, val_D)]
                        draw_prism(pts_punta, color_suelo)

                    if val_alpha > 0 and val_bt > 0:
                        h_inc = val_bt * math.tan(math.radians(val_alpha))
                        x_start_inc = val_B - val_bt
                        pts_inc = [(x_start_inc, val_eb + val_H), (val_B, val_eb + val_H),
                                   (val_B, val_eb + val_H + h_inc)]
                        draw_prism(pts_inc, color_suelo)

            except ValueError:
                pass

            ax.set_xlim(-max_x * 0.1, max_x * 1.1)
            ax.set_ylim(-L_val * 0.1, L_val * 1.1)
            ax.set_zlim(0, max_z * 1.05)

            ax.set_box_aspect([max_x, L_val, max_z])
            ax.view_init(elev=15, azim=-75)

            fig.subplots_adjust(left=0, right=1, bottom=0, top=1)

            canvas_widget = FigureCanvasTkAgg(fig, master=self.panel_grafico)
            canvas_widget.draw()
            self.canvas = canvas_widget.get_tk_widget()
            self.canvas.pack(expand=True, fill="both", padx=0, pady=0)

        else:
            self.canvas = tk.Canvas(self.panel_grafico, bg="#fdfdfd", highlightthickness=0)
            self.canvas.pack(expand=True, fill="both")

            try:
                val_alpha = float(self.entradas_dim["alpha"].get()) if "alpha" in self.entradas_dim else 0.0
                val_D = float(self.entradas_tec["d_desplante"].get()) if "d_desplante" in self.entradas_tec else 1.7
            except:
                val_alpha = 0.0
                val_D = 1.7

            try:
                import math
                if "Gavion" in tipo:
                    val_H = float(self.entradas_dim["H"].get())
                    val_hg = float(self.entradas_dim["h_g"].get())
                    val_bg = float(self.entradas_dim["b_g"].get())
                    n_gc = int(self.entradas_dim["n_gc"].get())
                    n_gi = int(self.entradas_dim["n_gi"].get())
                    val_hgi = float(self.entradas_dim["h_gi"].get())
                    n_gd = int(self.entradas_dim["n_gd"].get())
                    val_hgd = float(self.entradas_dim["h_gd"].get())

                    h_cols = []
                    for i in range(n_gi):
                        h_cols.append(max(val_H - (n_gi - i) * val_hgi, val_hg))
                    for i in range(n_gc):
                        h_cols.append(val_H)
                    for i in range(n_gd):
                        h_cols.append(max(val_H - (i + 1) * val_hgd, val_hg))

                    val_B_total = len(h_cols) * val_bg

                    f = min((w_can * 0.78) / val_B_total, (h_can * 0.72) / val_H) if val_B_total > 0 and val_H > 0 else 1
                    ox = (w_can - (val_B_total * f)) / 2
                    oy = min((h_can * 0.48) + (val_H * f / 2.0), h_can - 55)

                    bg_f = val_bg * f
                    hg_f = val_hg * f

                    y_suelo_izq = oy - (hg_f / 2)
                    self.canvas.create_line(0, y_suelo_izq, ox, y_suelo_izq, fill="#C19A6B", width=3)

                    max_h = max(h_cols) if h_cols else val_H
                    max_right_idx = len(h_cols) - 1
                    for i in range(len(h_cols) - 1, -1, -1):
                        if h_cols[i] == max_h:
                            max_right_idx = i
                            break

                    if len(h_cols) > 0:
                        x_start_der = ox + (max_right_idx + 1) * bg_f
                        y_start_der = oy - (max_h * f)
                        x_end_wall = ox + val_B_total * f

                        dy_out = (w_can - x_start_der) * math.tan(math.radians(val_alpha))
                        self.canvas.create_line(x_start_der, y_start_der, w_can, y_start_der - dy_out, fill="#C19A6B",
                                                width=3)

                    for c, h in enumerate(h_cols):
                        num_blocks = int(h / val_hg)
                        for b in range(num_blocks):
                            x1 = ox + c * bg_f
                            y1 = oy - b * hg_f
                            x2 = x1 + bg_f
                            y2 = y1 - hg_f
                            self.canvas.create_rectangle(x1, y1, x2, y2, fill="#95a5a6", outline="black", width=2)
                            self.canvas.create_oval(x1 + 4, y2 + 4, x2 - 4, y1 - 4, outline="#7f8c8d")

                    self.d_cota(ox, oy, ox + val_B_total * f, oy, f"B Total: {val_B_total:.2f}m", offset=30, eje="x")
                    self.d_cota(ox, oy, ox, oy - val_H * f, f"H Total: {val_H:.2f}m", offset=40, eje="y")

                else:
                    val_H_pantalla = float(self.entradas_dim["H"].get())
                    val_B = float(self.entradas_dim["B"].get())
                    val_eb = float(self.entradas_dim["eb"].get())
                    val_bp = float(self.entradas_dim["bp"].get())
                    val_be = float(self.entradas_dim["be"].get())
                    val_b1 = float(self.entradas_dim["b1"].get())
                    val_ec = float(self.entradas_dim["ec"].get())

                    h_real_dibujo = val_eb + val_H_pantalla + max(val_D, 1.0)
                    w_real_dibujo = val_B * 1.4
                    f = min((h_can * 0.68) / h_real_dibujo, (w_can * 0.74) / w_real_dibujo)
                    ox = (w_can - (val_B * f)) / 2
                    oy = min((h_can * 0.48) + ((val_eb + val_H_pantalla) * f / 2.0), h_can - 95)

                    H_pantalla, B, eb, bp, be, b1, ec, D_scaled = val_H_pantalla * f, val_B * f, val_eb * f, val_bp * f, val_be * f, val_b1 * f, val_ec * f, val_D * f
                    x_ini, y_base = ox + bp, oy - eb
                    y_tope = y_base - H_pantalla

                    if tipo == "Gravedad":
                        val_bt = val_B - val_bp - (val_b1 + val_ec + val_be)

                        x_back_top, x_back_bottom = x_ini + b1 + ec, x_ini + b1 + ec + be

                        if val_bt > 0: self.canvas.create_rectangle(x_back_bottom, y_base, ox + B, y_tope,
                                                                    fill="#C19A6B", outline="")
                        if be > 0: self.canvas.create_polygon(
                            [x_back_top, y_tope, x_back_bottom, y_tope, x_back_bottom, y_base], fill="#C19A6B",
                            outline="")
                        if val_alpha > 0:
                            ancho_relleno = be + (val_bt * f)
                            dy_inc = ancho_relleno * math.tan(math.radians(val_alpha))
                            self.canvas.create_polygon([x_back_top, y_tope, ox + B, y_tope, ox + B, y_tope - dy_inc],
                                                       fill="#E6D5B8", outline="")
                        if val_D > val_eb:
                            y_ground = oy - D_scaled
                            x_intersec = x_ini + (y_base - y_ground) * (b1 / H_pantalla) if H_pantalla > 0 else x_ini
                            self.canvas.create_polygon([ox, y_base, x_ini, y_base, x_intersec, y_ground, ox, y_ground],
                                                       fill="#C19A6B", outline="")

                        self.canvas.create_polygon([ox, oy, ox + B, oy, ox + B, oy - eb, ox, oy - eb], fill="#bdc3c7",
                                                   outline="black", width=2)
                        self.canvas.create_polygon(
                            [x_ini, y_base, x_back_bottom, y_base, x_back_top, y_tope, x_ini + b1, y_tope],
                            fill="#bdc3c7", outline="black", width=2)

                        self.d_cota(ox, oy, ox + B, oy, "B", offset=80, eje="x")
                        self.d_cota(ox, oy, ox + bp, oy, "bp", offset=50, eje="x")
                        if val_b1 > 0: self.d_cota(x_ini, y_base, x_ini + b1, y_base, "b1", offset=-10, eje="x")
                        self.d_cota(x_ini + b1, y_tope, x_back_top, y_tope, "ec", offset=-10, eje="x")
                        if val_be > 0: self.d_cota(x_back_top, y_base, x_back_bottom, y_base, "be", offset=-10, eje="x")
                        self.d_cota(x_back_bottom, oy, ox + B, oy, "bt", offset=50, eje="x")
                        x_cota_h = ox - 40
                        self.d_cota(x_cota_h, y_base, x_cota_h, y_tope, "H", offset=0, eje="y")
                        self.d_cota(x_cota_h, oy, x_cota_h, y_base, "eb", offset=0, eje="y")
                        if val_D > 0:
                            x_cota_d = ox + B + 35
                            self.d_cota(x_cota_d, oy, x_cota_d, oy - D_scaled, "D", offset=0, eje="y",
                                        color_custom="#C0392B")

                    elif tipo == "Voladizo":
                        val_bt = val_B - val_bp - (val_b1 + val_ec)

                        ancho_stem_base = b1 + ec
                        self.canvas.create_rectangle(x_ini + ancho_stem_base, y_base, ox + B, y_tope, fill="#C19A6B",
                                                     outline="")

                        if val_alpha > 0:
                            ancho_relleno = val_bt * f
                            dy_inc = ancho_relleno * math.tan(math.radians(val_alpha))
                            x_top_back = x_ini + b1 + ec
                            self.canvas.create_polygon([x_top_back, y_tope, ox + B, y_tope, ox + B, y_tope - dy_inc],
                                                       fill="#E6D5B8", outline="")

                        if val_D > val_eb:
                            y_ground = oy - D_scaled
                            x_intersec = x_ini + (y_base - y_ground) * (
                                        b1 / H_pantalla) if H_pantalla > 0 and b1 > 0 else x_ini
                            self.canvas.create_polygon([ox, y_base, x_ini, y_base, x_intersec, y_ground, ox, y_ground],
                                                       fill="#C19A6B", outline="")

                        self.canvas.create_polygon([ox, oy, ox + B, oy, ox + B, oy - eb, ox, oy - eb], fill="#bdc3c7",
                                                   outline="black", width=2)
                        puntos_tallo = [x_ini, y_base, x_ini + b1 + ec, y_base, x_ini + b1 + ec, y_tope, x_ini + b1,
                                        y_tope]
                        self.canvas.create_polygon(puntos_tallo, fill="#bdc3c7", outline="black", width=2)

                        self.d_cota(ox, oy, ox + B, oy, "B", offset=80, eje="x")
                        self.d_cota(ox, oy, ox + bp, oy, "bp", offset=50, eje="x")
                        if val_b1 > 0: self.d_cota(x_ini, y_base, x_ini + b1, y_base, "b1", offset=-10, eje="x")
                        self.d_cota(x_ini + b1, y_tope, x_ini + b1 + ec, y_tope, "ec", offset=-10, eje="x")
                        self.d_cota(x_ini + b1 + ec, oy, ox + B, oy, "bt", offset=50, eje="x")
                        x_cota_h = ox - 40
                        self.d_cota(x_cota_h, y_base, x_cota_h, y_tope, "H", offset=0, eje="y")
                        self.d_cota(x_cota_h, oy, x_cota_h, y_base, "eb", offset=0, eje="y")
                        if val_D > 0:
                            x_cota_d = ox + B + 35
                            self.d_cota(x_cota_d, oy, x_cota_d, oy - D_scaled, "D", offset=0, eje="y",
                                        color_custom="#C0392B")

            except ValueError:
                pass

    # ==========================================
    # 5. TABLAS DE ESTABILIDAD (FUERZAS)
    # ==========================================
    def ir_a_fuerzas_estabilizantes(self):
        self._volver_pestana_anterior = self.ir_a_fuerzas_estabilizantes
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")

        tk.Label(header, text="MÓDULO ESTÁTICO", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER,
                 fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="DISEÑO ASD/LRFD (ESTÁTICO)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER,
                 fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A GEOMETRÍA", bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"),
                  command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior), relief="flat", cursor="hand2", padx=10,
                  pady=5).pack(side="left", padx=10)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", bg="#2c3e50", fg="white", font=("Arial", 10, "bold"),
                  command=self.mostrar_menu_principal, relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left",
                                                                                                            padx=10)
        tk.Button(btn_center, text="SIGUIENTE: REVISIÓN SÍSMICA >", bg=COLOR_ACCION, fg="white",
                  font=("Arial", 10, "bold"), command=self.ir_a_revision_sismica, relief="flat", cursor="hand2",
                  padx=10, pady=5).pack(side="left", padx=10)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        self.scrollable_frame = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        self.scrollable_frame.bind("<Configure>",
                                   lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window(
            (self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0),
            window=self.scrollable_frame, anchor="n")

        def on_canvas_configure(e):
            canvas_scroll.itemconfig(canvas_window, width=e.width)

        canvas_scroll.bind("<Configure>", on_canvas_configure)

        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel(event):
            canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel)

        top_controls = tk.Frame(self.scrollable_frame, bg=COLOR_FONDO)
        top_controls.pack(expand=True, fill="x", padx=50, pady=(20, 0))

        f_combo = tk.Frame(top_controls, bg=COLOR_FONDO)
        f_combo.pack(expand=True)

        from tkinter import ttk

        if "Gavion" in self.tipo_muro_actual:
            tk.Label(f_combo, text="Nivel:", bg=COLOR_FONDO, font=("Arial", 10, "bold"), fg=COLOR_TEXTO).pack(
                side="left")
            try:
                import math
                val_H = float(self.datos_geo["H"])
                val_hg = float(self.datos_geo["h_g"])
                n_niveles = int(math.ceil(val_H / val_hg))
                opciones_niveles = ["Base del Muro (Global)"] + [
                    f"Fila {i} (Prof. {i * val_hg:.2f}m)" for i in range(1, n_niveles)
                ]
            except:
                opciones_niveles = ["Base del Muro (Global)"]

            self.combo_nivel = ttk.Combobox(f_combo, values=opciones_niveles, state="readonly", width=40)
            self.combo_nivel.current(0)
            self.combo_nivel.pack(side="left", padx=5)
            self.combo_nivel.bind("<<ComboboxSelected>>", self.actualizar_dashboard)
        else:
            self.combo_nivel = None

        tk.Label(f_combo, text=" |  Vista de Resultados:", bg=COLOR_FONDO, font=("Arial", 10, "bold"),
                 fg=COLOR_TEXTO).pack(side="left", padx=(10, 5))
        self.combo_modo = ttk.Combobox(f_combo, values=["1. Diseño ASD", "2. Diseño LRFD", "3. Desglose de Fuerzas"],
                                       state="readonly", width=25)
        self.combo_modo.current(0)
        self.combo_modo.pack(side="left", padx=5)
        self.combo_modo.bind("<<ComboboxSelected>>", self.actualizar_dashboard)

        tk.Button(f_combo, text="VER TABLAS NORMATIVAS", command=self.ir_a_diseno, bg="#34495E", fg="white",
                  font=("Arial", 9, "bold"), relief="flat", cursor="hand2", padx=10).pack(side="left", padx=15)
        if "Gavion" in self.tipo_muro_actual:
            tk.Button(f_combo, text="RESUMEN DE NIVELES", command=self.ir_a_resumen_niveles_gaviones_estatico,
                      bg="#2471A3", fg="white", font=("Arial", 9, "bold"), relief="flat",
                      cursor="hand2", padx=10).pack(side="left", padx=(0, 15))

        self.main_dashboard = tk.Frame(self.scrollable_frame, bg=COLOR_FONDO)
        self.main_dashboard.pack(expand=True, fill="both", padx=50, pady=10)

        self.actualizar_dashboard()

    def _obtener_columnas_gaviones(self):
        import math

        H = float(self.datos_geo["H"])
        bg = float(self.datos_geo["b_g"])
        hg = float(self.datos_geo["h_g"])
        n_gi = int(self.datos_geo["n_gi"])
        n_gc = max(1, int(self.datos_geo["n_gc"]))
        n_gd = int(self.datos_geo["n_gd"])
        h_gi = float(self.datos_geo["h_gi"])
        h_gd = float(self.datos_geo["h_gd"])

        h_cols = []
        for i in range(n_gi):
            h_cols.append(max(H - (n_gi - i) * h_gi, hg))
        for _ in range(n_gc):
            h_cols.append(H)
        for i in range(n_gd):
            h_cols.append(max(H - (i + 1) * h_gd, hg))

        if not h_cols:
            h_cols = [H]

        return h_cols, len(h_cols) * bg

    def _calcular_fuerzas_gaviones_estaticas(self):
        import math

        H = float(self.datos_geo["H"])
        bg = float(self.datos_geo["b_g"])
        hg = float(self.datos_geo["h_g"])
        n_gd = int(self.datos_geo["n_gd"])
        alpha_deg = float(self.datos_geo["alpha"])

        rho_muro = float(self.datos_suelo["rho_muro"])
        rho_e = float(self.datos_suelo["rho_e"])
        rho_f = float(self.datos_suelo["rho_f"])
        ka = self._calcular_ka_desde_datos()
        heq = self._actualizar_heq_automatico()
        D = float(self.datos_suelo["d_desplante"])
        kpf = float(self.datos_suelo["kpf"])

        h_cols, B_total = self._obtener_columnas_gaviones()
        total_niveles = max(1, int(math.ceil(H / hg)))
        talon_cols = list(range(len(h_cols) - n_gd, len(h_cols))) if n_gd > 0 else []
        ancho_talon = len(talon_cols) * bg

        def construir_resultado(niveles_eval, incluir_base, etiqueta, incluir_pv=None):
            if incluir_pv is None:
                incluir_pv = incluir_base or niveles_eval > 1
            z_eval = min(H, niveles_eval * hg)
            z_ref_ancho = max(0.0, H - ((niveles_eval - 1) * hg))
            columnas_nivel = [i for i, h in enumerate(h_cols) if h >= (z_ref_ancho - 1e-9)]
            B_nivel = (len(columnas_nivel) * bg) if columnas_nivel else B_total
            if incluir_base:
                B_nivel = B_total
            ancho_talon_h_prima = min(ancho_talon, min(n_gd, max(1, niveles_eval)) * bg) if n_gd > 0 else 0.0
            niveles_llv = n_gd if incluir_base else max(0, niveles_eval - 1)
            ancho_talon_nivel = min(ancho_talon, min(n_gd, niveles_llv) * bg) if n_gd > 0 else 0.0
            sum_f_m = 0.0
            sum_m_m = 0.0
            sum_f_s = 0.0
            sum_m_s = 0.0
            rows_muro = []
            rows_suelo = []
            col_ref_muro = min(columnas_nivel) if columnas_nivel else 0

            for fila_idx in range(niveles_eval):
                z_sup = H - (fila_idx * hg)
                z_inf = max(0.0, z_sup - hg)
                alto_fila = z_sup - z_inf
                if alto_fila <= 0:
                    continue

                ocupadas = [i for i, h in enumerate(h_cols) if h >= (z_sup - 1e-9)]
                if not ocupadas:
                    continue

                area = len(ocupadas) * bg * alto_fila
                fuerza = area * rho_muro
                momento = sum((bg * alto_fila * rho_muro) * (((col - col_ref_muro) + 0.5) * bg) for col in ocupadas)
                brazo = momento / fuerza if fuerza > 0 else 0.0
                sum_f_m += fuerza
                sum_m_m += momento
                rows_muro.append((f"Fila {fila_idx + 1}", f"{area:.2f}", f"{fuerza:.2f}", f"{brazo:.2f}", f"{momento:.2f}"))

            if talon_cols:
                franjas_talon = min(n_gd, max(0, niveles_eval - 1))
                for franja in range(1, franjas_talon + 1):
                    area = franja * bg * hg
                    fuerza = area * rho_e
                    brazo = 2.5 * franja * bg
                    momento = fuerza * brazo
                    sum_f_s += fuerza
                    sum_m_s += momento
                    rows_suelo.append((f"Franja {franja}", f"{area:.2f}", f"{fuerza:.2f}", f"{brazo:.2f}", f"{momento:.2f}"))

            h_prima = self._redondear_half_up(z_eval + (ancho_talon_h_prima * math.sin(math.radians(alpha_deg))), 3)
            Pa = 0.5 * ka * rho_e * (h_prima ** 2)
            Ph = Pa * math.cos(math.radians(alpha_deg))
            Pv = Pa * math.sin(math.radians(alpha_deg)) if incluir_pv else 0.0
            brazo_eh = h_prima if (incluir_base or niveles_eval >= total_niveles) else z_eval
            Meh = Ph * (brazo_eh / 3.0)

            FLLV = ancho_talon_nivel * ka * heq * rho_e if ancho_talon_nivel > 0 else 0.0
            if ancho_talon_nivel > 0:
                if incluir_base or niveles_eval >= total_niveles:
                    brazo_llv = B_nivel - (ancho_talon_nivel / 2.0)
                else:
                    brazo_llv = B_nivel - (max(0.0, ancho_talon_nivel - bg) / 2.0)
            else:
                brazo_llv = 0.0
            MLLV = FLLV * brazo_llv

            FLLH = rho_e * heq * ka * h_prima
            brazo_llh = h_prima if (incluir_base or niveles_eval >= total_niveles) else z_eval
            MLLH = FLLH * (brazo_llh / 2.0)

            if Pv > 0:
                m_pv = Pv * B_nivel
                sum_f_s += Pv
                sum_m_s += m_pv
                rows_suelo.append(("Pv - Empuje Vertical", "-", f"{Pv:.2f}", f"{B_nivel:.2f}", f"{m_pv:.2f}"))
            else:
                m_pv = 0.0

            D_fp = max(0.0, D - max(0.0, H - z_eval))
            F_pasiva_1 = 0.5 * kpf * rho_f * (D_fp ** 2)
            F_pasiva_2 = 0.0
            F_pasiva = F_pasiva_1 + F_pasiva_2
            M_pasiva = F_pasiva * (D_fp / 3.0) if D_fp > 0 else 0.0

            return {
                "Nivel": etiqueta,
                "Bval": B_nivel,
                "B_total": B_total,
                "ancho_talon_activo": ancho_talon_nivel,
                "h_prima": h_prima,
                "heq": heq,
                "FDC": sum_f_m,
                "MDC": sum_m_m,
                "FEV": sum_f_s,
                "MEV": sum_m_s,
                "FEH": Ph,
                "MEH": Meh,
                "Pa": Pa,
                "Pv": Pv,
                "MPv": m_pv,
                "D_FPp": D_fp,
                "FPp": F_pasiva,
                "MPp": M_pasiva,
                "FLLH": FLLH,
                "MLLH": MLLH,
                "FLLV": FLLV,
                "MLLV": MLLV,
                "niveles_eval": niveles_eval,
                "z_eval": z_eval,
                "incluir_base": incluir_base,
                "rows_muro": rows_muro,
                "rows_suelo": rows_suelo
            }

        niveles = [
            construir_resultado(i, False, f"Fila {i} (Prof. {min(H, i * hg):.2f}m)")
            for i in range(1, total_niveles)
        ]
        base_global = construir_resultado(total_niveles, True, "Base del Muro (Global)")
        return niveles, base_global

    def _calcular_cg_muro_gaviones(self, z_eval):
        import math

        H = float(self.datos_geo["H"])
        bg = float(self.datos_geo["b_g"])
        hg = float(self.datos_geo["h_g"])
        h_cols, _ = self._obtener_columnas_gaviones()

        z_lim = max(0.0, min(H, z_eval))
        filas = []
        sum_a = 0.0
        sum_ay = 0.0

        nivel_eval = int(math.ceil(z_lim / hg)) if hg > 0 else 0
        if nivel_eval <= 0:
            return filas, sum_a, 0.0

        h_cols_orden = sorted([max(0.0, h) for h in h_cols])
        h_central = max(h_cols_orden) if h_cols_orden else 0.0
        h_nivel = min(z_lim, nivel_eval * hg)

        alturas_nivel = []
        for h_col in h_cols:
            h_rel = h_col - (h_central - h_nivel)
            h_eff = max(0.0, min(h_nivel, h_rel))
            alturas_nivel.append(h_eff)

        for col_idx, h_eff in enumerate(alturas_nivel):
            if h_eff <= 1e-9:
                continue

            area = bg * h_eff
            y_cg = h_eff / 2.0

            sum_a += area
            sum_ay += area * y_cg
            filas.append((f"Gavion {col_idx + 1}", f"{bg:.2f}", f"{h_eff:.2f}", f"{area:.2f}", f"{y_cg:.2f}"))

        ycg = sum_ay / sum_a if sum_a > 0 else 0.0
        return filas, sum_a, ycg

    def _calcular_cg_suelo_gaviones(self, z_eval):
        import math

        H = float(self.datos_geo["H"])
        bg = float(self.datos_geo["b_g"])
        hg = float(self.datos_geo["h_g"])
        h_gd = float(self.datos_geo["h_gd"])
        n_gd = int(self.datos_geo["n_gd"])

        z_lim = max(0.0, min(H, z_eval))
        niveles_eval = int(math.ceil(z_lim / hg)) if hg > 0 else 0
        franjas_talon = min(n_gd, max(0, niveles_eval - 1))

        sum_a = 0.0
        sum_ay = 0.0
        for c in range(franjas_talon):
            h_s = (c + 1) * h_gd
            if h_s <= 0:
                continue
            h_s = min(h_s, z_lim)
            a_s = bg * h_s
            y_s = (H - h_s) + (h_s / 2.0)
            sum_a += a_s
            sum_ay += a_s * y_s

        return sum_ay / sum_a if sum_a > 0 else 0.0

    def _actualizar_sismo_gaviones_en_resultados(self):
        import math

        if "Gavion" not in self.tipo_muro_actual:
            return

        if not getattr(self, "res_fuerzas_gaviones", None):
            self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()

        phi_e = float(self.datos_suelo["phi_e"])
        H = float(self.datos_geo["H"])
        alpha = float(self.datos_geo["alpha"])
        z_val = float(self.datos_suelo["z"])
        fa_val = float(self.datos_suelo["Fa"])
        rho_e = float(self.datos_suelo["rho_e"])
        hg = float(self.datos_geo["h_g"])
        bg = float(self.datos_geo["b_g"])
        n_gd = int(self.datos_geo["n_gd"])
        h_gd = float(self.datos_geo["h_gd"])

        delta_a = (2.0 / 3.0) * phi_e
        kh = 0.6 * z_val * fa_val
        kv = 0.5 * kh
        theta_rad = math.atan(kh / (1.0 - kv)) if kv != 1.0 else 0.0
        phi_r = math.radians(phi_e)
        i_r = math.radians(alpha)
        da_r = math.radians(delta_a)

        n_ae = math.cos(phi_r) ** 2
        sq_ae = (math.sin(phi_r + da_r) * math.sin(phi_r - i_r)) / (math.cos(da_r) * math.cos(i_r))
        k_ae = n_ae / (math.cos(da_r) * ((1 + math.sqrt(max(0, sq_ae))) ** 2)) if n_ae != 0 else 0.0

        n_ad = (1 + kv) * (math.cos(phi_r - theta_rad) ** 2)
        sq_ad = (math.sin(phi_r + da_r) * math.sin(phi_r - i_r - theta_rad)) / (
                math.cos(da_r + theta_rad) * math.cos(i_r))
        k_ad = n_ad / (math.cos(theta_rad) * math.cos(da_r + theta_rad) * (
                (1 + math.sqrt(max(0, sq_ad))) ** 2)) if n_ad != 0 else 0.0

        objetivos = [(self.res_fuerzas, H)]
        objetivos.extend((rf, min(H, (idx + 1) * hg)) for idx, rf in enumerate(self.res_fuerzas_gaviones))

        for rf, z_eval in objetivos:
            _, _, ycg_muro = self._calcular_cg_muro_gaviones(z_eval)
            ycg_suelo = self._calcular_cg_suelo_gaviones(z_eval)
            eae = 0.5 * rho_e * (z_eval ** 2) * k_ae
            ead = 0.5 * rho_e * (z_eval ** 2) * k_ad
            df = max(0.0, ead - eae)
            fdc = float(rf.get("FDC", 0.0))
            fev = float(rf.get("FEV", 0.0))
            fpir = (fdc + fev) * kh
            mpir = ((fdc * ycg_muro) + (fev * ycg_suelo)) * kh
            mpae = df * (2.0 / 3.0) * z_eval
            rf.update({"FPAE": df, "MPAE": mpae, "FPIR": fpir, "MPIR": mpir})

    def actualizar_dashboard(self, event=None):
        for w in self.main_dashboard.winfo_children(): w.destroy()

        import math
        try:
            es_base_global_gavion = False
            ug_gavion = 0.80
            if "Gavion" in self.tipo_muro_actual:
                self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
                nivel_sel = self.combo_nivel.get() if self.combo_nivel else "Base del Muro (Global)"
                es_base_global_gavion = nivel_sel == "Base del Muro (Global)"
                if es_base_global_gavion:
                    rf_actual = self.res_fuerzas
                else:
                    nivel_idx = self.combo_nivel.current() if self.combo_nivel else 0
                    rf_actual = self.res_fuerzas_gaviones[max(0, nivel_idx - 1)]

                H = float(self.datos_geo["H"])
                B_val_asd = float(rf_actual["Bval"])
                h_prima = float(rf_actual.get("h_prima", H))
                heq = float(rf_actual.get("heq", self._calcular_heq_desde_altura()))
                c_f = float(self.datos_suelo["c_f"])
                ug_gavion = float(self.datos_suelo.get("ug", 0.80))

                sum_f_m = float(rf_actual.get("FDC", 0.0))
                sum_m_m = float(rf_actual.get("MDC", 0.0))
                sum_f_s_earth = float(rf_actual.get("FEV", 0.0))
                sum_m_s_earth = float(rf_actual.get("MEV", 0.0))
                Ph = float(rf_actual.get("FEH", 0.0))
                Meh = float(rf_actual.get("MEH", 0.0))
                Pa = float(rf_actual.get("Pa", 0.0))
                Pv = float(rf_actual.get("Pv", 0.0))
                MPv = float(rf_actual.get("MPv", 0.0))
                F_pasiva = float(rf_actual.get("FPp", 0.0))
                M_pasiva = float(rf_actual.get("MPp", 0.0))
                FLLH = float(rf_actual.get("FLLH", 0.0))
                MLLH = float(rf_actual.get("MLLH", 0.0))
                FLLV = float(rf_actual.get("FLLV", 0.0))
                MLLV = float(rf_actual.get("MLLV", 0.0))
                rows_muro = list(rf_actual.get("rows_muro", []))
                rows_suelo = list(rf_actual.get("rows_suelo", []))
            else:
                H = float(self.datos_geo["H"])
                B = float(self.datos_geo["B"])
                eb = float(self.datos_geo["eb"])
                bp = float(self.datos_geo["bp"])
                b1 = float(self.datos_geo["b1"])
                ec = float(self.datos_geo["ec"])
                bt = float(self.datos_geo["bt"])
                be = float(self.datos_geo["be"])
                alpha_deg = float(self.datos_geo["alpha"])

                rho_muro = float(self.datos_suelo["rho_muro"])
                rho_e = float(self.datos_suelo["rho_e"])
                rho_f = float(self.datos_suelo["rho_f"])
                ka = float(self.datos_suelo["ka"])
                heq = self._actualizar_heq_automatico()
                D = float(self.datos_suelo["d_desplante"])
                c_f = float(self.datos_suelo["c_f"])
                kpf = float(self.datos_suelo["kpf"])

                sum_f_m, sum_m_m = 0, 0
                sum_f_s_earth, sum_m_s_earth = 0, 0
                Ph, Meh = 0.0, 0.0
                Pa, Pv, MPv = 0.0, 0.0, 0.0
                FLLV, MLLV, FLLH, MLLH = 0.0, 0.0, 0.0, 0.0
                F_pasiva, M_pasiva = 0.0, 0.0

                rows_muro, rows_suelo = [], []
                B_val_asd = B
                h_prima = H + eb + ((bt + be) * math.sin(math.radians(alpha_deg)))

                Pa = 0.5 * ka * rho_e * (h_prima ** 2)
                Ph = Pa * math.cos(math.radians(alpha_deg))
                Pv = Pa * math.sin(math.radians(alpha_deg))
                Meh = Ph * (h_prima / 3)

                FLLV = (bt + be) * heq * rho_e
                brazo_LLV = B - ((bt + be) / 2.0)
                MLLV = FLLV * brazo_LLV

                FLLH = rho_e * heq * ka * h_prima
                MLLH = FLLH * (h_prima / 2)

                rows_m_data = [
                    ("1 (Base)", B * eb, B / 2),
                    ("2 (Pantalla Frontal)", 0.5 * b1 * H, bp + b1 * 2 / 3),
                    ("3 (Pantalla Central)", ec * H, bp + b1 + ec / 2),
                    ("4 (Espuelón)", 0.5 * be * H, bp + b1 + ec + be / 3)
                ]
                for n, a, br in rows_m_data:
                    if a > 0:
                        f = a * rho_muro;
                        m = f * br
                        sum_f_m += f;
                        sum_m_m += m
                        rows_muro.append((n, f"{a:.2f}", f"{f:.2f}", f"{br:.2f}", f"{m:.2f}"))

                area_inc = 0.5 * (bt + be) * ((bt + be) * math.sin(math.radians(alpha_deg))) if alpha_deg > 0 else 0.0
                area_punta = bp * max(0.0, D - eb)

                rows_s_data = [
                    ("1 (Talón)", bt * H, rho_e, B - bt / 2),
                    ("2 (Espuelón)", 0.5 * be * H, rho_e, bp + b1 + ec + be * 2 / 3),
                    ("3 (Relleno inclinado)", area_inc, rho_e, B - (bt + be) / 3),
                    ("4 (Punta)", area_punta, rho_e, bp / 2)
                ]

                for n, a, rho_val, br in rows_s_data:
                    if a > 0:
                        f = a * rho_val;
                        m = f * br
                        sum_f_s_earth += f;
                        sum_m_s_earth += m
                        rows_suelo.append((n, f"{a:.2f}", f"{f:.2f}", f"{br:.2f}", f"{m:.2f}"))

                if Pv > 0:
                    m_pv = Pv * B
                    MPv = m_pv
                    sum_f_s_earth += Pv;
                    sum_m_s_earth += m_pv
                    rows_suelo.append(("5 (Pv - Empuje Vertical)", "-", f"{Pv:.2f}", f"{B:.2f}", f"{m_pv:.2f}"))

                F_pasiva = 0.5 * kpf * rho_f * (D ** 2)
                M_pasiva = F_pasiva * (D / 3)

                self.res_fuerzas = {
                    "FDC": sum_f_m, "MDC": sum_m_m, "FEV": sum_f_s_earth, "MEV": sum_m_s_earth,
                    "FEH": Ph, "MEH": Meh, "FPp": F_pasiva, "MPp": M_pasiva,
                    "FLLH": FLLH, "MLLH": MLLH, "FLLV": FLLV, "MLLV": MLLV, "Bval": B_val_asd,
                    "h_prima": h_prima, "heq": heq
                }

            modo = self.combo_modo.get()

            def crear_tabla_parametros(parent, titulo, filas, widths=None):
                if titulo:
                    tk.Label(parent, text=titulo.upper(), font=("Helvetica", 11, "bold"), fg="#2980B9",
                             bg=COLOR_FONDO).pack(pady=(15, 5))
                f_card = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
                f_card.pack(fill="x", padx=20, pady=2)

                if widths is None: widths = [12, 12, 8]

                for i, row in enumerate(filas):
                    bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                    f_row = tk.Frame(f_card, bg=bg_row)
                    f_row.pack(fill="x", padx=1, pady=1)

                    param = row[0];
                    val = row[1];
                    unit = row[2];
                    desc = row[3]

                    tk.Label(f_row, text=param, font=("Arial", 9, "bold"), bg=bg_row, fg="#2C3E50", width=widths[0],
                             anchor="e").pack(side="left", padx=5, pady=4)
                    tk.Label(f_row, text=val, font=("Arial", 9), bg=bg_row, fg="#2C3E50", width=widths[1]).pack(
                        side="left", padx=5)
                    tk.Label(f_row, text=unit, font=("Arial", 9), bg=bg_row, fg="#7F8C8D", width=widths[2]).pack(
                        side="left", padx=5)
                    tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_row, fg="#5D6D7E", anchor="w").pack(
                        side="left", fill="x", expand=True, padx=5)

                    if len(row) > 4:
                        estado = row[4]
                        if estado:
                            es_cumple = str(estado).strip().lower() == "cumple"
                            color_bg = "#D5F5E3" if es_cumple else "#FADBD8"
                            color_fg = "#196F3D" if es_cumple else "#922B21"
                            tk.Label(f_row, text=estado, font=("Arial", 9, "bold"), bg=color_bg, fg=color_fg, width=12,
                                     relief="solid", bd=1).pack(side="right", padx=10, pady=2)

            if "ASD" in modo or "LRFD" in modo:
                tk.Label(self.main_dashboard, text="CÁLCULO DE FUERZAS ESTÁTICAS Y DESGLOSE (SERVICIO)",
                         font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(5, 0))

                f_borde_resumen = tk.Frame(self.main_dashboard, bg="black", bd=1)
                f_borde_resumen.pack(pady=5, fill="x", padx=20)

                datos_resumen = [
                    ("Empuje Tierra (FEH)", f"{Ph:.2f} kN", "Momento (MEH)", f"{Meh:.2f} kN*m", "#C0392B"),
                    ("Carga Viva Horiz (FLLH)", f"{FLLH:.2f} kN", "Momento (MLLH)", f"{MLLH:.2f} kN*m", "#C0392B"),
                    ("Peso Muro (FDC)", f"{sum_f_m:.2f} kN", "Momento (MDC)", f"{sum_m_m:.2f} kN*m", "#196F3D"),
                    ("Peso Suelo (FEV)", f"{sum_f_s_earth:.2f} kN", "Momento (MEV)", f"{sum_m_s_earth:.2f} kN*m",
                     "#196F3D"),
                    ("Carga Viva Vert (FLLV)", f"{FLLV:.2f} kN", "Momento (MLLV)", f"{MLLV:.2f} kN*m", "#196F3D"),
                    ("Desplante (FPp)", f"{F_pasiva:.2f} kN", "Momento (MPp)", f"{M_pasiva:.2f} kN*m", "#196F3D")
                ]

                for i, (l1, v1, l2, v2, color) in enumerate(datos_resumen):
                    tk.Label(f_borde_resumen, text=l1, bg="#EBEDEF", font=("Arial", 9, "bold"), width=25, anchor="e",
                             padx=5, pady=3).grid(row=i, column=0, padx=1, pady=1, sticky="nsew")
                    tk.Label(f_borde_resumen, text=v1, bg="white", font=("Arial", 9, "bold"), fg=color, width=15,
                             anchor="w", padx=5, pady=3).grid(row=i, column=1, padx=1, pady=1, sticky="nsew")
                    tk.Label(f_borde_resumen, text=l2, bg="#EBEDEF", font=("Arial", 9, "bold"), width=25, anchor="e",
                             padx=5, pady=3).grid(row=i, column=2, padx=1, pady=1, sticky="nsew")
                    tk.Label(f_borde_resumen, text=v2, bg="white", font=("Arial", 9, "bold"), fg=color, width=15,
                             anchor="w", padx=5, pady=3).grid(row=i, column=3, padx=1, pady=1, sticky="nsew")

                for col in range(4): f_borde_resumen.grid_columnconfigure(col, weight=1)

            if "ASD" in modo:
                tk.Label(self.main_dashboard, text="DISEÑO ASD ESTÁTICO (Ratios de Demanda/Capacidad D/C)",
                         font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(15, 0))

                MU = Meh + MLLH
                MR1 = sum_m_m + sum_m_s_earth + M_pasiva
                MR2 = MR1 + MLLV
                FS_V1 = MR1 / MU if MU > 0 else 999.99
                FS_V2 = MR2 / MU if MU > 0 else 999.99
                filas_volteo = [
                    ("MU:", f"{MU:.4f}", "[kN*m]", "{Momento desestabilizante total (estático)}"),
                    ("MR1:", f"{MR1:.4f}", "[kN*m]", "{Momento estabilizante Caso 1}"),
                    ("MR2:", f"{MR2:.4f}", "[kN*m]", "{Momento estabilizante Caso 2}"),
                    ("FS V1:", f"{FS_V1:.4f}", "-", "{Factor de seguridad Caso 1}",
                     "Cumple" if FS_V1 >= 3.0 else "No Cumple"),
                    ("FS V2:", f"{FS_V2:.4f}", "-", "{Factor de seguridad Caso 2}",
                     "Cumple" if FS_V2 >= 3.0 else "No Cumple"),
                    ("FS Req:", "3.00", "-", "{Factor de seguridad requerido para VOLTEO ESTÁTICO}")
                ]
                crear_tabla_parametros(self.main_dashboard, "1. Condición de Volteo (ASD)", filas_volteo)

                eMAX = B_val_asd / 6.0
                FV1 = sum_f_m + sum_f_s_earth
                FV2 = FV1 + FLLV
                e1 = abs((B_val_asd / 2.0) - ((MR1 - MU) / FV1)) if FV1 > 0 else 999.99
                e2 = abs((B_val_asd / 2.0) - ((MR2 - MU) / FV2)) if FV2 > 0 else 999.99
                DC_E1 = e1 / eMAX if eMAX > 0 else 999.99
                DC_E2 = e2 / eMAX if eMAX > 0 else 999.99
                filas_exc = [
                    ("eMAX:", f"{eMAX:.4f}", "[m]", "{Excentricidad máxima permitida B/6}"),
                    ("Fv1:", f"{FV1:.4f}", "[kN]", "{Fuerza vertical total Caso 1}"),
                    ("Fv2:", f"{FV2:.4f}", "[kN]", "{Fuerza vertical total Caso 2}"),
                    ("e1:", f"{e1:.4f}", "[m]", "{Excentricidad calculada Caso 1}"),
                    ("e2:", f"{e2:.4f}", "[m]", "{Excentricidad calculada Caso 2}"),
                    ("D/C E1:", f"{DC_E1:.4f}", "-", "{Ratio demanda capacidad Caso 1}",
                     "Cumple" if DC_E1 <= 1.0 else "No Cumple"),
                    ("D/C E2:", f"{DC_E2:.4f}", "-", "{Ratio demanda capacidad Caso 2}",
                     "Cumple" if DC_E2 <= 1.0 else "No Cumple")
                ]
                crear_tabla_parametros(self.main_dashboard, "2. Excentricidad (eMAX < B/6) ASD", filas_exc)

                qADM = float(self.datos_suelo["qu"]) * 9.81 * 10 * float(self.datos_suelo["phi_qu"])

                if "Gavion" in self.tipo_muro_actual:
                    qp1 = (FV1 / B_val_asd) * (1 - 6 * e1 / B_val_asd) if B_val_asd > 0 else 999.99
                    qt1 = (FV1 / B_val_asd) * (1 + 6 * e1 / B_val_asd) if B_val_asd > 0 else 999.99
                    qp2 = (FV2 / B_val_asd) * (1 - 6 * e2 / B_val_asd) if B_val_asd > 0 else 999.99
                    qt2 = (FV2 / B_val_asd) * (1 + 6 * e2 / B_val_asd) if B_val_asd > 0 else 999.99
                else:
                    qp1 = (FV1 / B_val_asd) * (1 + 6 * e1 / B_val_asd) if B_val_asd > 0 else 999.99
                    qt1 = (FV1 / B_val_asd) * (1 - 6 * e1 / B_val_asd) if B_val_asd > 0 else 999.99
                    qp2 = (FV2 / B_val_asd) * (1 + 6 * e2 / B_val_asd) if B_val_asd > 0 else 999.99
                    qt2 = (FV2 / B_val_asd) * (1 - 6 * e2 / B_val_asd) if B_val_asd > 0 else 999.99

                DC_P1 = qADM / qp1 if qp1 > 0 else 0
                DC_P2 = qADM / qp2 if qp2 > 0 else 0

                filas_portante = [
                    ("qADM:", f"{qADM:.4f}", "[kN/m²]", "{Esfuerzo admisible del suelo}"),
                    ("qp1:", f"{qp1:.4f}", "[kN/m²]", "{Carga sobre la punta Caso 1}"),
                    ("qt1:", f"{qt1:.4f}", "[kN/m²]", "{Carga sobre el talón Caso 1}"),
                    ("qp2:", f"{qp2:.4f}", "[kN/m²]", "{Carga sobre la punta Caso 2}"),
                    ("qt2:", f"{qt2:.4f}", "[kN/m²]", "{Carga sobre el talón Caso 2}"),
                    ("FS P1:", f"{DC_P1:.4f}", "-", "{Factor de seguridad capacidad portante Caso 1}",
                     "Cumple" if DC_P1 >= 3.0 else "No Cumple"),
                    ("FS P2:", f"{DC_P2:.4f}", "-", "{Factor de seguridad capacidad portante Caso 2}",
                     "Cumple" if DC_P2 >= 3.0 else "No Cumple"),
                    ("FS Req:", "3.00", "-", "{Factor de seguridad requerido para ASD}")
                ]
                crear_tabla_parametros(self.main_dashboard, "3. Capacidad Portante ASD", filas_portante)

                phi_e_val = float(self.datos_suelo["phi_e"])
                c_f_val = float(self.datos_suelo["c_f"])

                k_reduction = 2 / 3

                FU = Ph + FLLH
                FR1_desl = FV1 * math.tan(
                    math.radians(k_reduction * phi_e_val)) + B_val_asd * k_reduction * c_f_val + F_pasiva
                FR2_desl = FV2 * math.tan(
                    math.radians(k_reduction * phi_e_val)) + B_val_asd * k_reduction * c_f_val + F_pasiva
                FS_H1 = FR1_desl / FU if FU > 0 else 999.99
                FS_H2 = FR2_desl / FU if FU > 0 else 999.99

                filas_desl = [
                    ("k=", f"{k_reduction:.4f}", "-", "{Factor de reducción de fricción y cohesión base}"),
                    ("FU:", f"{FU:.4f}", "[kN]", "{Fuerza desestabilizante total (estático)}"),
                    ("FR1:", f"{FR1_desl:.4f}", "[kN]", "{Fuerza estabilizante Caso 1}"),
                    ("FR2:", f"{FR2_desl:.4f}", "[kN]", "{Fuerza estabilizante Caso 2}"),
                    ("FS H1:", f"{FS_H1:.4f}", "-", "{Factor de seguridad Caso 1}",
                     "Cumple" if FS_H1 >= 1.6 else "No Cumple"),
                    ("FS H2:", f"{FS_H2:.4f}", "-", "{Factor de seguridad Caso 2}",
                     "Cumple" if FS_H2 >= 1.6 else "No Cumple"),
                    ("FS Req:", "1.60", "-", "{Factor de seguridad ASD para deslizamiento}")
                ]
                crear_tabla_parametros(self.main_dashboard, "4. Deslizamiento ASD", filas_desl)

            elif "LRFD" in modo:
                tk.Label(self.main_dashboard, text="DISEÑO LRFD ESTÁTICO (Strength I/ Strength II)",
                         font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(15, 0))

                def crear_tabla_lrfd_condicion(parent, titulo, headers, data):
                    if titulo: tk.Label(parent, text=titulo.upper(), font=("Helvetica", 11, "bold"), fg="#2980B9",
                                        bg=COLOR_FONDO).pack(pady=(15, 5))
                    f_card = tk.Frame(parent, bg="#FFFFFF", bd=1, relief="solid")
                    f_card.pack(fill="x", pady=2, padx=20)
                    f_tabla = tk.Frame(f_card, bg="#BDC3C7")
                    f_tabla.pack(fill="x", padx=0, pady=0)

                    for j, h in enumerate(headers):
                        tk.Label(f_tabla, text=h, font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50", width=18,
                                 pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
                        f_tabla.grid_columnconfigure(j, weight=1)

                    for i, row in enumerate(data):
                        bg_row = "#FFFFFF" if i % 2 == 0 else "#FDFEFE"
                        for j, val in enumerate(row):
                            fg_col = "#2C3E50"
                            font_style = ("Arial", 9)
                            if j == len(headers) - 1:
                                es_cumple = str(val).strip().lower() == "cumple"
                                color_bg_est = "#D5F5E3" if es_cumple else "#FADBD8"
                                color_fg_est = "#196F3D" if es_cumple else "#922B21"
                                tk.Label(f_tabla, text=val, font=("Arial", 9, "bold"), bg=color_bg_est, fg=color_fg_est,
                                         pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)
                            else:
                                tk.Label(f_tabla, text=val, font=font_style, bg=bg_row, fg=fg_col, pady=5).grid(
                                    row=i + 1, column=j, sticky="nsew", padx=1, pady=1)

                qADM_l = float(self.datos_suelo["qu"]) * 9.81 * 10 * float(self.datos_suelo["phi_qu"])

                c_f_val = float(self.datos_suelo["c_f"])
                phi_f_v = float(self.datos_suelo["phi_f"])

                k1 = 2 / 3
                mu_val_fric = math.tan(math.radians(k1 * phi_f_v))

                data_combinations_s1 = [
                    ("S", 1.00, 1.00, 1.00, 1.00, 1.00),
                    ("1", 0.90, 1.50, 1.00, 1.75, 1.75),
                    ("2", 1.25, 1.50, 1.00, 1.75, 1.75),
                    ("3", 0.90, 1.50, 1.35, 1.75, 1.75),
                    ("4", 0.90, 1.00, 1.35, 1.75, 1.75),
                    ("5", 1.25, 1.50, 1.35, 1.75, 1.75),
                    ("6", 1.25, 1.00, 1.35, 1.75, 0.00),
                    ("7", 1.25, 1.50, 1.00, 1.75, 0.00)
                ]

                data_combinations_s2 = [
                    ("S", 1.00, 1.00, 1.00, 1.00, 1.00),
                    ("1", 0.90, 1.50, 1.00, 1.35, 1.35),
                    ("2", 1.25, 1.50, 1.00, 1.35, 1.35),
                    ("3", 0.90, 1.50, 1.35, 1.35, 1.35),
                    ("4", 0.90, 1.00, 1.35, 1.35, 1.35),
                    ("5", 1.25, 1.50, 1.35, 1.35, 1.35),
                    ("6", 1.25, 1.00, 1.35, 1.35, 0.00),
                    ("7", 1.25, 1.50, 1.00, 1.35, 0.00)
                ]

                def generate_check_data(comb_data, Bv, q_adm):
                    v, e, d = [], [], []
                    p_suelo, p_roca_dentro, p_roca_fuera = [], [], []

                    phi_tau = 0.90
                    phi_ep = 0.50

                    for caso, f_DC, f_EH, f_EV, f_LLh, f_LLv in comb_data:
                        mu_eh = Meh * f_EH
                        mu_llh = MLLH * f_LLh
                        mu_val = mu_eh + mu_llh

                        mr_dc = sum_m_m * f_DC
                        mr_ev = sum_m_s_earth * f_EV
                        mr_pp = M_pasiva * f_EH
                        mr_llv = MLLV * f_LLv
                        mr_val = mr_dc + mr_ev + mr_pp + mr_llv
                        dc_v = mu_val / mr_val if mr_val > 0 else 999.99
                        v.append((caso, f"{mu_val:.3f}", f"{mr_val:.3f}", f"{dc_v:.3f}",
                                  "Cumple" if dc_v <= 1.0 else "No Cumple"))

                        fv_dc = sum_f_m * f_DC
                        fv_ev = sum_f_s_earth * f_EV
                        fv_llv = FLLV * f_LLv
                        fv = fv_dc + fv_ev + fv_llv

                        e_1 = Bv / 2.0
                        e_2 = (mr_val - mu_val) / fv if fv > 0 else 0.0
                        e_c = e_1 - e_2
                        e_max = Bv / 6.0
                        dc_e = e_c / e_max if e_max > 0 else 999.9
                        e.append((caso, f"{fv:.3f}", f"{e_c:.3f}", f"{dc_e:.3f}",
                                  "Cumple" if abs(dc_e) <= 1.0 else "No Cumple"))

                        den_suelo = Bv - (2.0 * e_c)
                        sig_v_suelo = fv / den_suelo if den_suelo > 0 else 999.9
                        dc_p_suelo = sig_v_suelo / q_adm if q_adm > 0 else 999.9
                        p_suelo.append((caso, f"{sig_v_suelo:.3f}", f"{dc_p_suelo:.3f}",
                                        "Cumple" if dc_p_suelo <= 1.0 else "No Cumple"))

                        sigma_prom_roca = fv / Bv if Bv > 0 else 999.9
                        factor_excentricidad = (6.0 * e_c / Bv) if Bv > 0 else 0.0
                        sig_v_max_roca = sigma_prom_roca * (1.0 + factor_excentricidad) if Bv > 0 else 999.9
                        sig_v_min_roca = sigma_prom_roca * (1.0 - factor_excentricidad) if Bv > 0 else 999.9
                        dc_p_roca1 = sig_v_max_roca / q_adm if q_adm > 0 else 999.9
                        p_roca_dentro.append(
                            (caso, f"{sig_v_max_roca:.3f}", f"{sig_v_min_roca:.3f}", f"{dc_p_roca1:.3f}",
                             "Cumple" if dc_p_roca1 <= 1.0 else "No Cumple"))

                        den_roca_fuera = 3.0 * ((Bv / 2.0) - e_c)
                        sig_v_max_roca2 = (2.0 * fv) / den_roca_fuera if den_roca_fuera > 0 else 999.9
                        sig_v_min_roca2 = 0.0
                        dc_p_roca2 = sig_v_max_roca2 / q_adm if q_adm > 0 else 999.9
                        p_roca_fuera.append(
                            (caso, f"{sig_v_max_roca2:.3f}", f"{sig_v_min_roca2:.1f}", f"{dc_p_roca2:.3f}",
                             "Cumple" if dc_p_roca2 <= 1.0 else "No Cumple"))

                        fd_eh = Ph * f_EH
                        fd_llh = FLLH * f_LLh
                        fd = fd_eh + fd_llh

                        mu_contacto = mu_val_fric if (("Gavion" not in self.tipo_muro_actual) or es_base_global_gavion) else ug_gavion
                        fr_friccion = fv * mu_contacto
                        fr_cohesion = Bv * c_f_val
                        fr1 = fr_friccion + fr_cohesion
                        fr_pasiva = F_pasiva * f_EH
                        fr_t = (phi_tau * fr1) + (phi_ep * fr_pasiva)
                        dc_d = fd / fr_t if fr_t > 0 else 999.9
                        d.append((caso, f"{fd:.3f}", f"{fr1:.3f}", f"{fr_t:.3f}", f"{dc_d:.3f}",
                                  "Cumple" if dc_d <= 1.0 else "No Cumple"))

                    return v, e, d, p_suelo, p_roca_dentro, p_roca_fuera

                v_s1, e_s1, d_s1, p_suelo_s1, p_roca_d_s1, p_roca_f_s1 = generate_check_data(data_combinations_s1,
                                                                                             B_val_asd, qADM_l)
                v_s2, e_s2, d_s2, p_suelo_s2, p_roca_d_s2, p_roca_f_s2 = generate_check_data(data_combinations_s2,
                                                                                             B_val_asd, qADM_l)


                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN A LA CONDICIÓN DE VOLTEO LRFD",
                                           ["Strength I", "MU [kN*m]", "MR [kN*m]", "Ratio D/C", "ESTADO"], v_s1)
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN A LA CONDICIÓN DE VOLTEO LRFD",
                                           ["Strength II", "MU [kN*m]", "MR [kN*m]", "Ratio D/C", "ESTADO"], v_s2)

                def crear_tabla_parametros(parent, titulo, filas, widths=None):
                    f_card = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
                    f_card.pack(padx=20, pady=2)
                    if widths is None: widths = [12, 12, 8]
                    for i, row in enumerate(filas):
                        bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                        f_row = tk.Frame(f_card, bg=bg_row)
                        f_row.pack(padx=1, pady=1)
                        tk.Label(f_row, text=row[0], font=("Arial", 9, "bold"), bg=bg_row, fg="#2C3E50",
                                 width=widths[0], anchor="e").pack(side="left", padx=5, pady=4)
                        tk.Label(f_row, text=row[1], font=("Arial", 9), bg=bg_row, fg="#2C3E50", width=widths[1]).pack(
                            side="left", padx=5)
                        tk.Label(f_row, text=row[2], font=("Arial", 9), bg=bg_row, fg="#7F8C8D", width=widths[2]).pack(
                            side="left", padx=5)
                        tk.Label(f_row, text=row[3], font=("Arial", 9, "italic"), bg=bg_row, fg="#5D6D7E",
                                 anchor="w").pack(side="left", fill="x", expand=True, padx=5)

                crear_tabla_parametros(self.main_dashboard, "", [("eMAX:", f"{B_val_asd / 6.0:.4f}", "[m]",
                                                                  "{Excentricidad máxima permitida B/6}")])
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN A LA CONDICIÓN DE EXCENTRICIDAD LRFD",
                                           ["Strength I", "Fv [kN]", "e [m]", "Ratio D/C", "ESTADO"], e_s1)
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN A LA CONDICIÓN DE EXCENTRICIDAD LRFD",
                                           ["Strength II", "Fv [kN]", "e [m]", "Ratio D/C", "ESTADO"], e_s2)

                crear_tabla_parametros(self.main_dashboard, "",
                                       [("φqu*qu:", f"{qADM_l:.4f}", "[kN/m²]", "{Esfuerzo admisible del suelo}")])

                tk.Label(self.main_dashboard, text="Cimentado sobre suelo", font=("Arial", 11, "bold"), bg=COLOR_FONDO,
                         fg="#34495E").pack(pady=(15, 0))
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE LA CAPACIDAD PORTANTE LRFD",
                                           ["Strength I", "σv [kN/m²]", "Ratio D/C", "ESTADO"], p_suelo_s1)
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE LA CAPACIDAD PORTANTE LRFD",
                                           ["Strength II", "σv [kN/m²]", "Ratio D/C", "ESTADO"], p_suelo_s2)

                tk.Label(self.main_dashboard, text="Cimentado sobre roca (Dentro del tercio central)",
                         font=("Arial", 11, "bold"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(15, 0))
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE LA CAPACIDAD PORTANTE LRFD",
                                           ["Strength I", "σv max [kN/m²]", "σv min [kN/m²]", "Ratio D/C", "ESTADO"],
                                           p_roca_d_s1)
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE LA CAPACIDAD PORTANTE LRFD",
                                           ["Strength II", "σv max [kN/m²]", "σv min [kN/m²]", "Ratio D/C", "ESTADO"],
                                           p_roca_d_s2)

                tk.Label(self.main_dashboard, text="Cimentado sobre roca (Fuera del tercio central)",
                         font=("Arial", 11, "bold"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(15, 0))
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE LA CAPACIDAD PORTANTE LRFD",
                                           ["Strength I", "σv max [kN/m²]", "σv min [kN/m²]", "Ratio D/C", "ESTADO"],
                                           p_roca_f_s1)
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE LA CAPACIDAD PORTANTE LRFD",
                                           ["Strength II", "σv max [kN/m²]", "σv min [kN/m²]", "Ratio D/C", "ESTADO"],
                                           p_roca_f_s2)

                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE DESLIZAMIENTO LRFD",
                                           ["Strength I", "Fd demand [kN]", "FR1 [kN]", "FRT [kN]", "Ratio D/C",
                                            "ESTADO"], d_s1)
                crear_tabla_lrfd_condicion(self.main_dashboard, "REVISIÓN DE DESLIZAMIENTO LRFD",
                                           ["Strength II", "Fd demand [kN]", "FR1 [kN]", "FRT [kN]", "Ratio D/C",
                                            "ESTADO"], d_s2)
            elif "Desglose" in modo:
                tk.Label(self.main_dashboard, text="DESGLOSE MATEMÁTICO DE FUERZAS ESTÁTICAS (SERVICIO)",
                         font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(10, 0))

                def crear_tabla_tecnica(parent, titulo, cabeceras, filas, color_enfasis, totales=None, anchos=None):
                    f_card = tk.Frame(parent, bg="#FFFFFF", bd=1, relief="solid")
                    f_card.pack(fill="x", pady=10, padx=20)
                    lbl_tit = tk.Label(f_card, text=titulo.upper(), font=("Helvetica", 10, "bold"), bg="#EBEDEF",
                                       fg="#2C3E50", pady=6, anchor="w", padx=15)
                    lbl_tit.pack(fill="x")
                    f_tabla = tk.Frame(f_card, bg="#BDC3C7")
                    f_tabla.pack(fill="x", padx=0, pady=0)

                    if not anchos: anchos = [15] * len(cabeceras); anchos[0] = 35

                    for j, h in enumerate(cabeceras):
                        tk.Label(f_tabla, text=h, font=("Arial", 9, "bold"), bg="#F2F4F4", fg="#2C3E50",
                                 width=anchos[j], pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
                        f_tabla.grid_columnconfigure(j, weight=1 if j == 0 else 0)

                    def is_a_number(s):
                        try:
                            float(str(s).replace(',', '').replace('(', '').replace(')', '')); return True
                        except ValueError:
                            return False

                    for i, row in enumerate(filas):
                        bg_row = "#FFFFFF" if i % 2 == 0 else "#FDFEFE"
                        for j in range(len(cabeceras)):
                            val = row[j]
                            es_numero = j > 0 and val != "-" and is_a_number(val)
                            fg_color = color_enfasis if es_numero else "#2C3E50"
                            font_style = ("Arial", 9, "bold") if es_numero else ("Arial", 9)

                            tk.Label(f_tabla, text=val, font=font_style, bg=bg_row, fg=fg_color, width=anchos[j],
                                     pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)

                    if totales:
                        row_idx = len(filas) + 1
                        for j, val in enumerate(totales):
                            if val != "":
                                tk.Label(f_tabla, text=val, font=("Arial", 9, "bold"), bg="#EAECEE",
                                         fg=color_enfasis if j > 0 else "#2C3E50", pady=8).grid(row=row_idx, column=j,
                                                                                                sticky="nsew", padx=1,
                                                                                                pady=1)
                            else:
                                tk.Label(f_tabla, text="", bg="#EAECEE").grid(row=row_idx, column=j, sticky="nsew",
                                                                              padx=1, pady=1)

                cabeceras_desest = ["Componente", "Variable", "Fuerza [kN]", "Momento [kN*m]"]
                filas_desest = [("Empuje de Tierra Activo", f"H'={h_prima:.2f}m", f"{Ph:.2f}", f"{Meh:.2f}"),
                                ("Carga Viva Horizontal", f"Heq={heq:.4f}m", f"{FLLH:.2f}", f"{MLLH:.2f}")]
                crear_tabla_tecnica(self.main_dashboard, "Fuerzas de Empuje y Sobrecarga", cabeceras_desest,
                                    filas_desest, "#C0392B",
                                    ["TOTAL DESESTABILIZANTE", "", f"{Ph + FLLH:.2f}", f"{Meh + MLLH:.2f}"],
                                    [35, 15, 15, 15])

                if "Gavion" in self.tipo_muro_actual:
                    filas_pv = [
                        ("Pa", f"{Pa:.3f}", "kN", "Empuje activo resultante"),
                        ("FEH H", f"{Ph:.3f}", "kN", "Componente horizontal del empuje activo"),
                        ("FEH V / Pv", f"{Pv:.3f}", "kN", "Componente vertical del empuje activo"),
                        ("MPv", f"{MPv:.3f}", "kN*m", "Momento estabilizante de Pv")
                    ]
                    crear_tabla_parametros(self.main_dashboard, "Componente Vertical del Empuje Activo", filas_pv,
                                           [14, 14, 10])

                cabeceras_est = ["Elemento", "Área [m²]", "Fuerza [kN]", "Brazo [m]", "Momento [kN*m]"]
                crear_tabla_tecnica(self.main_dashboard, "Peso Propio del Muro", cabeceras_est, rows_muro, "#196F3D",
                                    ["TOTAL MURO", "", f"{sum_f_m:.2f}", "", f"{sum_m_m:.2f}"], [30, 12, 15, 12, 15])
                if rows_suelo: crear_tabla_tecnica(self.main_dashboard, "Peso del Suelo Estabilizante", cabeceras_est,
                                                   rows_suelo, "#196F3D",
                                                   ["TOTAL SUELO", "", f"{sum_f_s_earth:.2f}", "",
                                                    f"{sum_m_s_earth:.2f}"], [30, 12, 15, 12, 15])

                filas_extras = []
                if FLLV > 0: filas_extras.append(("Carga Viva Vertical (LLV)", f"{FLLV:.3f}", f"{MLLV:.3f}"))
                if F_pasiva > 0: filas_extras.append(
                    ("Desplante del Terreno (Pasivo)", f"{F_pasiva:.2f}", f"{M_pasiva:.2f}"))
                if filas_extras: crear_tabla_tecnica(self.main_dashboard, "Fuerzas Estabilizantes Adicionales",
                                                     ["Componente", "Fuerza [kN]", "Momento [kN*m]"], filas_extras,
                                                     "#196F3D", None, [40, 20, 20])

        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error de Cálculo", f"Error armando el módulo técnico: {e}")

    def _niveles_gaviones_para_resumen(self, incluir_sismo=False):
        self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
        if incluir_sismo:
            self._actualizar_sismo_gaviones_en_resultados()
        niveles = [self.res_fuerzas] + list(self.res_fuerzas_gaviones)
        nombres = [f"Nivel {i}" for i in range(1, len(niveles) + 1)]
        return nombres, niveles

    def _comb_lrfd_gaviones(self):
        s1 = [
            ("S", 1.00, 1.00, 1.00, 1.00, 1.00),
            ("1", 0.90, 1.50, 1.00, 1.75, 1.75),
            ("2", 1.25, 1.50, 1.00, 1.75, 1.75),
            ("3", 0.90, 1.50, 1.35, 1.75, 1.75),
            ("4", 0.90, 1.00, 1.35, 1.75, 1.75),
            ("5", 1.25, 1.50, 1.35, 1.75, 1.75),
            ("6", 1.25, 1.00, 1.35, 1.75, 0.00),
            ("7", 1.25, 1.50, 1.00, 1.75, 0.00)
        ]
        s2 = [
            ("S", 1.00, 1.00, 1.00, 1.00, 1.00),
            ("1", 0.90, 1.50, 1.00, 1.35, 1.35),
            ("2", 1.25, 1.50, 1.00, 1.35, 1.35),
            ("3", 0.90, 1.50, 1.35, 1.35, 1.35),
            ("4", 0.90, 1.00, 1.35, 1.35, 1.35),
            ("5", 1.25, 1.50, 1.35, 1.35, 1.35),
            ("6", 1.25, 1.00, 1.35, 1.35, 0.00),
            ("7", 1.25, 1.50, 1.00, 1.35, 0.00)
        ]
        ex = [
            ("1", 1.00, 1.00, 1.00, 0.00, 0.00, 0.50, 1.00),
            ("2", 1.00, 1.00, 1.00, 0.00, 0.00, 1.00, 0.50),
            ("3", 1.00, 1.00, 1.00, 1.00, 0.00, 0.50, 1.00),
            ("4", 1.00, 1.00, 1.00, 1.00, 0.00, 1.00, 0.50),
            ("5", 1.00, 1.00, 1.00, 1.00, 1.00, 0.50, 1.00),
            ("6", 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.50)
        ]
        return s1, s2, ex

    def _ratios_asd_gavion(self, rf, sismico=False):
        import math

        B = float(rf.get("Bval", 1.0))
        FDC = float(rf.get("FDC", 0.0))
        MDC = float(rf.get("MDC", 0.0))
        FEV = float(rf.get("FEV", 0.0))
        MEV = float(rf.get("MEV", 0.0))
        FEH = float(rf.get("FEH", 0.0))
        MEH = float(rf.get("MEH", 0.0))
        FPp = float(rf.get("FPp", 0.0))
        MPp = float(rf.get("MPp", 0.0))
        FLLH = float(rf.get("FLLH", 0.0))
        MLLH = float(rf.get("MLLH", 0.0))
        FLLV = float(rf.get("FLLV", 0.0))
        MLLV = float(rf.get("MLLV", 0.0))
        FPAE = float(rf.get("FPAE", 0.0)) if sismico else 0.0
        MPAE = float(rf.get("MPAE", 0.0)) if sismico else 0.0
        FPIR = float(rf.get("FPIR", 0.0)) if sismico else 0.0
        MPIR = float(rf.get("MPIR", 0.0)) if sismico else 0.0

        mu = MEH + MLLH + MPAE + MPIR
        mr1 = MDC + MEV + MPp
        mr2 = mr1 + MLLV
        fv1 = FDC + FEV
        fv2 = fv1 + FLLV
        emax = B / (4.0 if sismico else 6.0)
        e1 = abs((B / 2.0) - ((mr1 - mu) / fv1)) if fv1 > 0 else 999.99
        e2 = abs((B / 2.0) - ((mr2 - mu) / fv2)) if fv2 > 0 else 999.99
        qadm = float(self.datos_suelo["qu"]) * 9.81 * 10.0 * float(self.datos_suelo["phi_qu"])
        qp1 = (fv1 / B) * (1 - 6 * e1 / B) if B > 0 else 999.99
        qp2 = (fv2 / B) * (1 - 6 * e2 / B) if B > 0 else 999.99
        phi_e = float(self.datos_suelo["phi_e"])
        c_f = float(self.datos_suelo["c_f"])
        k = 2.0 / 3.0
        fu = FEH + FLLH + FPAE + FPIR
        fr1 = fv1 * math.tan(math.radians(k * phi_e)) + B * k * c_f + FPp
        fr2 = fv2 * math.tan(math.radians(k * phi_e)) + B * k * c_f + FPp

        def fs_portante(esfuerzo):
            return qadm / esfuerzo if esfuerzo > 0 else 0.0

        sigma_roca_d1 = (fv1 / B) * (1.0 + 6.0 * e1 / B) if B > 0 else 999.99
        sigma_roca_d2 = (fv2 / B) * (1.0 + 6.0 * e2 / B) if B > 0 else 999.99
        den_roca_f1 = 3.0 * ((B / 2.0) - e1)
        den_roca_f2 = 3.0 * ((B / 2.0) - e2)
        sigma_roca_f1 = (2.0 * fv1) / den_roca_f1 if den_roca_f1 > 0 else 999.99
        sigma_roca_f2 = (2.0 * fv2) / den_roca_f2 if den_roca_f2 > 0 else 999.99

        return {
            "volteo": [mr1 / mu if mu > 0 else 999.99, mr2 / mu if mu > 0 else 999.99],
            "excentricidad": [e1 / emax if emax > 0 else 999.99, e2 / emax if emax > 0 else 999.99],
            "portante_suelo": [fs_portante(qp1), fs_portante(qp2)],
            "portante_roca_dentro": [fs_portante(sigma_roca_d1), fs_portante(sigma_roca_d2)],
            "portante_roca_fuera": [fs_portante(sigma_roca_f1), fs_portante(sigma_roca_f2)],
            "deslizamiento": [fr1 / fu if fu > 0 else 999.99, fr2 / fu if fu > 0 else 999.99]
        }

    def _ratios_lrfd_gavion(self, rf, combinaciones, sismico=False):
        import math

        B = float(rf.get("Bval", 1.0))
        FDC = float(rf.get("FDC", 0.0))
        MDC = float(rf.get("MDC", 0.0))
        FEV = float(rf.get("FEV", 0.0))
        MEV = float(rf.get("MEV", 0.0))
        FEH = float(rf.get("FEH", 0.0))
        MEH = float(rf.get("MEH", 0.0))
        FPp = float(rf.get("FPp", 0.0))
        MPp = float(rf.get("MPp", 0.0))
        FLLH = float(rf.get("FLLH", 0.0))
        MLLH = float(rf.get("MLLH", 0.0))
        FLLV = float(rf.get("FLLV", 0.0))
        MLLV = float(rf.get("MLLV", 0.0))
        FPAE = float(rf.get("FPAE", 0.0))
        MPAE = float(rf.get("MPAE", 0.0))
        FPIR = float(rf.get("FPIR", 0.0))
        MPIR = float(rf.get("MPIR", 0.0))
        qadm = float(self.datos_suelo["qu"]) * 9.81 * 10.0 * float(self.datos_suelo["phi_qu"])
        c_f = float(self.datos_suelo["c_f"])
        phi_f = float(self.datos_suelo["phi_f"])
        ug = float(self.datos_suelo.get("ug", 0.80))
        mu_base = math.tan(math.radians((2.0 / 3.0) * phi_f))
        mu_contacto = mu_base if bool(rf.get("incluir_base", False)) else ug
        phi_tau = 0.90
        phi_ep = 0.50
        e_lim = B / (4.0 if sismico else 6.0)

        salida = {
            "volteo": [], "excentricidad": [], "portante_suelo": [],
            "portante_roca_dentro": [], "portante_roca_fuera": [], "deslizamiento": []
        }
        for comb in combinaciones:
            if sismico:
                caso, f_DC, f_EH, f_EV, f_LLh, f_LLv, f_EQPAE, f_EQPIR = comb
                mu_val = MEH * f_EH + MLLH * f_LLh + MPAE * f_EQPAE + MPIR * f_EQPIR
                fd = FEH * f_EH + FLLH * f_LLh + FPAE * f_EQPAE + FPIR * f_EQPIR
            else:
                caso, f_DC, f_EH, f_EV, f_LLh, f_LLv = comb
                mu_val = MEH * f_EH + MLLH * f_LLh
                fd = FEH * f_EH + FLLH * f_LLh

            mr_val = MDC * f_DC + MEV * f_EV + MPp * f_EH + MLLV * f_LLv
            fv = FDC * f_DC + FEV * f_EV + FLLV * f_LLv
            e = (B / 2.0) - ((mr_val - mu_val) / fv) if fv > 0 else 0.0
            den_suelo = B - 2.0 * e
            sig_suelo = fv / den_suelo if den_suelo > 0 else 999.99
            dc_suelo = sig_suelo / qadm if qadm > 0 else 999.99
            sig_roca_d = (fv / B) * (1.0 + 6.0 * e / B) if B > 0 else 999.99
            dc_roca_d = sig_roca_d / qadm if qadm > 0 else 999.99
            den_roca_f = 3.0 * ((B / 2.0) - e)
            sig_roca_f = (2.0 * fv) / den_roca_f if den_roca_f > 0 else 999.99
            dc_roca_f = sig_roca_f / qadm if qadm > 0 else 999.99
            fr1 = fv * mu_contacto + B * c_f
            frt = phi_tau * fr1 + phi_ep * FPp * f_EH

            salida["volteo"].append(mu_val / mr_val if mr_val > 0 else 999.99)
            salida["excentricidad"].append(e / e_lim if e_lim > 0 else 999.99)
            salida["portante_suelo"].append(dc_suelo)
            salida["portante_roca_dentro"].append(dc_roca_d)
            salida["portante_roca_fuera"].append(dc_roca_f)
            salida["deslizamiento"].append(fd / frt if frt > 0 else 999.99)

        return salida

    def _crear_pantalla_resumen_niveles_gaviones(self, titulo, subtitulo, volver_cmd, sismico=False):
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text=titulo, font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text=subtitulo, font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)
        texto_volver = "< VOLVER AL DISEÑO SÍSMICO" if sismico else "< VOLVER AL DISEÑO ESTÁTICO"
        tk.Button(btn_center, text=texto_volver, command=volver_cmd, bg="#7f8c8d", fg="white",
                  font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=15, pady=5).pack(side="left", padx=10)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)
        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        main_frame = tk.Frame(canvas_scroll, bg=COLOR_FONDO)
        main_frame.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((0, 0), window=main_frame, anchor="nw")

        def on_canvas_configure(event):
            canvas_scroll.itemconfig(canvas_window, width=event.width)

        canvas_scroll.bind("<Configure>", on_canvas_configure)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel(event):
            canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel)

        center = tk.Frame(main_frame, bg=COLOR_FONDO)
        center.pack(expand=True, fill="both", padx=40, pady=20)

        nombres, niveles = self._niveles_gaviones_para_resumen(incluir_sismo=sismico)
        s1, s2, ex = self._comb_lrfd_gaviones()

        def crear_matriz(parent, titulo_tabla, filas, criterio, limite):
            tk.Label(parent, text=titulo_tabla.upper(), font=("Helvetica", 11, "bold"), fg="#2980B9",
                     bg=COLOR_FONDO).pack(pady=(16, 5))
            f_card = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
            f_card.pack(fill="x", padx=10, pady=2)
            headers = ["Caso"] + nombres
            for j, h in enumerate(headers):
                ancho = 18 if j == 0 else 14
                tk.Label(f_card, text=h, font=("Arial", 8, "bold"), bg="#EBEDEF", fg="#2C3E50",
                         width=ancho, pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
                f_card.grid_columnconfigure(j, weight=1)
            for i, (etiqueta, valores) in enumerate(filas, start=1):
                bg_row = "#FFFFFF" if i % 2 else "#F8F9FA"
                tk.Label(f_card, text=etiqueta, font=("Arial", 8, "bold"), bg=bg_row, fg="#2C3E50",
                         pady=5).grid(row=i, column=0, sticky="nsew", padx=1, pady=1)
                for j, valor in enumerate(valores, start=1):
                    if criterio == "min":
                        cumple = valor >= limite
                    elif criterio == "absmax":
                        cumple = abs(valor) <= limite
                    else:
                        cumple = valor <= limite
                    bg_val = "#D5F5E3" if cumple else "#FADBD8"
                    fg_val = "#196F3D" if cumple else "#922B21"
                    tk.Label(f_card, text=f"{valor:.3f}", font=("Arial", 8, "bold"), bg=bg_val, fg=fg_val,
                             pady=5).grid(row=i, column=j, sticky="nsew", padx=1, pady=1)

        tk.Label(center, text="Resumen de niveles evaluados", font=("Arial", 13, "bold"),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(0, 5))

        asd_por_nivel = [self._ratios_asd_gavion(rf, sismico=sismico) for rf in niveles]
        crear_matriz(center, "ASD - Volteo", [
            ("Caso 1", [d["volteo"][0] for d in asd_por_nivel]),
            ("Caso 2", [d["volteo"][1] for d in asd_por_nivel])
        ], "min", 2.0 if sismico else 3.0)
        crear_matriz(center, "ASD - Excentricidad", [
            ("Caso 1", [d["excentricidad"][0] for d in asd_por_nivel]),
            ("Caso 2", [d["excentricidad"][1] for d in asd_por_nivel])
        ], "absmax", 1.0)
        crear_matriz(center, "ASD - Capacidad Portante - Suelo", [
            ("Caso 1", [d["portante_suelo"][0] for d in asd_por_nivel]),
            ("Caso 2", [d["portante_suelo"][1] for d in asd_por_nivel])
        ], "min", 1.5 if sismico else 3.0)
        crear_matriz(center, "ASD - Capacidad Portante - Roca dentro del tercio central", [
            ("Caso 1", [d["portante_roca_dentro"][0] for d in asd_por_nivel]),
            ("Caso 2", [d["portante_roca_dentro"][1] for d in asd_por_nivel])
        ], "min", 1.5 if sismico else 3.0)
        crear_matriz(center, "ASD - Capacidad Portante - Roca fuera del tercio central", [
            ("Caso 1", [d["portante_roca_fuera"][0] for d in asd_por_nivel]),
            ("Caso 2", [d["portante_roca_fuera"][1] for d in asd_por_nivel])
        ], "min", 1.5 if sismico else 3.0)
        crear_matriz(center, "ASD - Deslizamiento", [
            ("Caso 1", [d["deslizamiento"][0] for d in asd_por_nivel]),
            ("Caso 2", [d["deslizamiento"][1] for d in asd_por_nivel])
        ], "min", 1.05 if sismico else 1.5)

        if sismico:
            ratios_ext = [self._ratios_lrfd_gavion(rf, ex, sismico=True) for rf in niveles]
            casos = [c[0] for c in ex]
            for clave, titulo_sec, criterio in [
                ("volteo", "LRFD Extreme Event I - Volteo", "max"),
                ("excentricidad", "LRFD Extreme Event I - Excentricidad", "absmax"),
                ("portante_suelo", "LRFD Extreme Event I - Capacidad Portante - Suelo", "max"),
                ("portante_roca_dentro", "LRFD Extreme Event I - Capacidad Portante - Roca dentro del tercio central", "max"),
                ("portante_roca_fuera", "LRFD Extreme Event I - Capacidad Portante - Roca fuera del tercio central", "max"),
                ("deslizamiento", "LRFD Extreme Event I - Deslizamiento", "max")
            ]:
                crear_matriz(center, titulo_sec, [
                    (caso, [datos[clave][idx] for datos in ratios_ext]) for idx, caso in enumerate(casos)
                ], criterio, 1.0)
        else:
            for nombre_strength, comb in [("Strength I", s1), ("Strength II", s2)]:
                ratios = [self._ratios_lrfd_gavion(rf, comb, sismico=False) for rf in niveles]
                casos = [c[0] for c in comb]
                for clave, nombre_falla, criterio in [
                    ("volteo", "Volteo", "max"),
                    ("excentricidad", "Excentricidad", "absmax"),
                    ("portante_suelo", "Capacidad Portante - Suelo", "max"),
                    ("portante_roca_dentro", "Capacidad Portante - Roca dentro del tercio central", "max"),
                    ("portante_roca_fuera", "Capacidad Portante - Roca fuera del tercio central", "max"),
                    ("deslizamiento", "Deslizamiento", "max")
                ]:
                    crear_matriz(center, f"LRFD {nombre_strength} - {nombre_falla}", [
                        (caso, [datos[clave][idx] for datos in ratios]) for idx, caso in enumerate(casos)
                    ], criterio, 1.0)

    def ir_a_resumen_niveles_gaviones_estatico(self):
        self._crear_pantalla_resumen_niveles_gaviones(
            "MÓDULO ESTÁTICO", "Resumen de niveles evaluados",
            self.ir_a_fuerzas_estabilizantes, sismico=False
        )

    def ir_a_resumen_niveles_gaviones_sismico(self):
        self._crear_pantalla_resumen_niveles_gaviones(
            "MÓDULO SÍSMICO", "Resumen de niveles evaluados",
            self.ir_a_estabilidad_sismo_asd, sismico=True
        )
    # ==========================================
    # 6. PESTAÑA DE DISEÑO (TABLAS LRFD Y ASD)
    # ==========================================
    def ir_a_diseno(self):
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="TABLAS DE REFERENCIA NORMATIVA", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER,
                 fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="FACTORES LRFD Y ASD", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg="white").pack(
            pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER AL DISEÑO (ESTÁTICO)", command=self.ir_a_fuerzas_estabilizantes,
                  bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=15,
                  pady=5).pack(side="left", padx=10)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        main_frame = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        main_frame.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window(
            (self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0), window=main_frame,
            anchor="n")

        def on_canvas_configure(event):
            canvas_scroll.itemconfig(canvas_window, width=event.width)

        canvas_scroll.bind("<Configure>", on_canvas_configure)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel(event):
            canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel)

        center_f = tk.Frame(main_frame, bg=COLOR_FONDO)
        center_f.pack(expand=True, fill="both", padx=50, pady=20)

        HEAD_F = ("Arial", 9, "bold")
        CELL_F = ("Arial", 9)
        WIDTH_CELL = 12

        tk.Label(center_f, text="TABLA DE FACTORES ASD", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=10)
        f_asd_table = tk.Frame(center_f, bg="white", bd=1, relief="solid")
        f_asd_table.pack(pady=5, anchor="center")
        headers_asd = ["CONDICIÓN", "CONSTRUCCIÓN", "ESTÁTICO", "SISMO", "PSEUDO ESTÁTICO"]
        data_asd = [
            ("Deslizamiento", "1.60", "1.60", "Diseño", "1.05"),
            ("Volcamiento", ">= 3.00", ">= 3.00", "Diseño", ">= 2.00"),
            ("Excentricidad", "<= 1/6", "<= 1/6", "Diseño", "<= 1/4"),
            ("Estabilidad (Larga)", "1.20", "1.50", "Diseño", "1.05"),
            ("Estabilidad (Corta)", "1.20", "1.30", "50% Diseño", "1.00")
        ]
        for j, h in enumerate(headers_asd): tk.Label(f_asd_table, text=h, bg="#EBEDEF", font=HEAD_F, width=18, pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
        for i, row in enumerate(data_asd):
            bg_row = "#F8F9FA" if i % 2 == 0 else "#FFFFFF"
            for j, val in enumerate(row): tk.Label(f_asd_table, text=val, bg=bg_row, font=CELL_F, pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)

        tk.Label(center_f, text="TABLAS DE COMBINACIONES LRFD (AASHTO)", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(20, 10))

        head_lrfd = ["Caso", "DC", "EH", "EV", "LLh", "LLv", "EQ PAE", "EQ PIR"]

        def crear_tabla_lrfd(parent, titulo, data):
            f_cont = tk.Frame(parent, bg=COLOR_FONDO)
            f_cont.pack(pady=10)
            tk.Label(f_cont, text=titulo, font=("Arial", 10, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(anchor="w")
            f_tab = tk.Frame(f_cont, bg="white", bd=1, relief="solid")
            f_tab.pack()
            for j, h in enumerate(head_lrfd): tk.Label(f_tab, text=h, bg="#EBEDEF", width=WIDTH_CELL, font=HEAD_F, pady=6).grid(row=0, column=j, padx=1, pady=1, sticky="nsew")
            for i, r in enumerate(data):
                bg_row = "#F8F9FA" if i % 2 == 0 else "#FFFFFF"
                for j, v in enumerate(r):
                    tk.Label(f_tab, text=f"{v:.2f}" if isinstance(v, float) else v, bg=bg_row, font=CELL_F, pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)

        data_s1 = [("S", 1.00, 1.00, 1.00, 1.00, 1.00, 0.00, 0.00), ("1", 0.90, 1.50, 1.00, 1.75, 1.75, 0.00, 0.00), ("2", 1.25, 1.50, 1.00, 1.75, 1.75, 0.00, 0.00), ("3", 0.90, 1.50, 1.35, 1.75, 1.75, 0.00, 0.00), ("4", 0.90, 1.00, 1.35, 1.75, 1.75, 0.00, 0.00), ("5", 1.25, 1.50, 1.35, 1.75, 1.75, 0.00, 0.00), ("6", 1.25, 1.00, 1.35, 1.75, 0.00, 0.00, 0.00), ("7", 1.25, 1.50, 1.00, 1.75, 0.00, 0.00, 0.00)]
        crear_tabla_lrfd(center_f, "Strength I", data_s1)

        data_s2 = [("S", 1.00, 1.00, 1.00, 1.00, 1.00, 0.00, 0.00), ("1", 0.90, 1.50, 1.00, 1.35, 1.35, 0.00, 0.00), ("2", 1.25, 1.50, 1.00, 1.35, 1.35, 0.00, 0.00), ("3", 0.90, 1.50, 1.35, 1.35, 1.35, 0.00, 0.00), ("4", 0.90, 1.00, 1.35, 1.35, 1.35, 0.00, 0.00), ("5", 1.25, 1.50, 1.35, 1.35, 1.35, 0.00, 0.00), ("6", 1.25, 1.00, 1.35, 1.35, 0.00, 0.00, 0.00), ("7", 1.25, 1.50, 1.00, 1.35, 0.00, 0.00, 0.00)]
        crear_tabla_lrfd(center_f, "Strength II", data_s2)

        data_ext = [("1", 1.00, 1.00, 1.00, 0.00, 0.00, 0.50, 1.00), ("2", 1.00, 1.00, 1.00, 0.00, 0.00, 1.00, 0.50), ("3", 1.00, 1.00, 1.00, 1.00, 0.00, 0.50, 1.00), ("4", 1.00, 1.00, 1.00, 1.00, 0.00, 1.00, 0.50), ("5", 1.00, 1.00, 1.00, 1.00, 1.00, 0.50, 1.00), ("6", 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.50)]
        crear_tabla_lrfd(center_f, "Extreme Event I", data_ext)
    # ==========================================
    # 9. PESTAÑA DE REVISIÓN SÍSMICA
    # ==========================================
    def ir_a_revision_sismica(self):
        self._volver_pestana_anterior = self.ir_a_revision_sismica
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO SÍSMICO", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(
            pady=(15, 0))
        tk.Label(header, text="REVISIÓN SÍSMICA", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER,
                 fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER AL DISEÑO ESTÁTICO", command=self.ir_a_fuerzas_estabilizantes, bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=15, pady=5).pack(side="left", padx=10)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior), bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=15, pady=5).pack(side="left", padx=10)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=15, pady=5).pack(side="left", padx=10)
        tk.Button(btn_center, text="SIGUIENTE: DISEÑO SÍSMICO >", command=self.ir_a_estabilidad_sismo_asd, bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=15, pady=5).pack(side="left", padx=10)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)
        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        scrollable_frame = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        canvas_window = canvas_scroll.create_window(
            (self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0),
            window=scrollable_frame, anchor="n")
        scrollable_frame.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))

        def on_canvas_configure(event):
            canvas_scroll.itemconfig(canvas_window, width=event.width)

        canvas_scroll.bind("<Configure>", on_canvas_configure)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_sismo(event):
            canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_sismo)

        top_center = tk.Frame(scrollable_frame, bg=COLOR_FONDO)
        top_center.pack(expand=True, fill="x", padx=50, pady=(20, 0))

        from tkinter import ttk
        combo_nivel = None
        if "Gavion" in self.tipo_muro_actual:
            try:
                self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
                self._actualizar_sismo_gaviones_en_resultados()
            except Exception:
                self.res_fuerzas_gaviones = []

        if "Gavion" in self.tipo_muro_actual and getattr(self, "res_fuerzas_gaviones", None):
            tk.Label(top_center, text="Seleccione el Nivel a Evaluar:", bg=COLOR_FONDO,
                     font=("Arial", 10, "bold")).pack(side="left")
            opciones_niveles = ["Base del Muro (Global)"] + [d["Nivel"] for d in self.res_fuerzas_gaviones]
            combo_nivel = ttk.Combobox(top_center, values=opciones_niveles, state="readonly", width=40)
            combo_nivel.current(0)
            combo_nivel.pack(side="left", padx=10)

        main_center = tk.Frame(scrollable_frame, bg=COLOR_FONDO)
        main_center.pack(expand=True, fill="both", padx=50, pady=20)

        def actualizar_tablas_sismo(event=None):
            for widget in main_center.winfo_children(): widget.destroy()

            import math
            try:
                phi_e = float(self.datos_suelo["phi_e"])
                H = float(self.datos_geo["H"])
                alpha = float(self.datos_geo["alpha"])
                z_val = float(self.datos_suelo["z"])
                fa_val = float(self.datos_suelo["Fa"])
                rho_e = float(self.datos_suelo["rho_e"])
                rho_muro = float(self.datos_suelo["rho_muro"])
                ka = float(self.datos_suelo["ka"])
                be = float(self.datos_geo["be"]) if "Gavion" not in self.tipo_muro_actual else 0.0
            except Exception as e:
                tk.Label(main_center, text=f"Faltan datos para la revisión sísmica. ({e})",
                         fg="red", font=("Arial", 11), bg=COLOR_FONDO).pack(pady=20)
                scrollable_frame.update_idletasks()
                canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all"))
                return

            delta_a = (2.0 / 3.0) * phi_e
            beta = math.degrees(math.atan(be / H)) if H > 0 else 0.0
            kh = 0.6 * z_val * fa_val
            kv = 0.5 * kh
            theta_rad = math.atan(kh / (1.0 - kv)) if kv != 1.0 else 0.0
            theta_deg = math.degrees(theta_rad)

            phi_r, beta_r, i_r, da_r = math.radians(phi_e), math.radians(beta), math.radians(alpha), math.radians(
                delta_a)

            n_ae = math.cos(phi_r - beta_r) ** 2
            sq_ae = (math.sin(phi_r + da_r) * math.sin(phi_r - i_r)) / (
                        math.cos(da_r + beta_r) * math.cos(i_r - beta_r))
            k_ae = n_ae / ((math.cos(beta_r) ** 2) * math.cos(da_r + beta_r) * (
                        (1 + math.sqrt(max(0, sq_ae))) ** 2)) if n_ae != 0 else 0

            n_ad = (1 + kv) * (math.cos(phi_r - beta_r - theta_rad) ** 2)
            sq_ad = (math.sin(phi_r + da_r) * math.sin(phi_r - i_r - theta_rad)) / (
                        math.cos(da_r + beta_r + theta_rad) * math.cos(i_r - beta_r))
            k_ad = n_ad / (math.cos(theta_rad) * (math.cos(beta_r) ** 2) * math.cos(da_r + beta_r + theta_rad) * (
                        (1 + math.sqrt(max(0, sq_ad))) ** 2)) if n_ad != 0 else 0

            def crear_tabla_parametros(parent, titulo, filas, widths=None):
                tk.Label(parent, text=titulo.upper(), font=("Helvetica", 11, "bold"), fg="#2980B9",
                         bg=COLOR_FONDO).pack(pady=(15, 5))
                f_card = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
                f_card.pack(fill="x", padx=20, pady=2)
                if widths is None: widths = [12, 12, 10]
                for i, row in enumerate(filas):
                    bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                    f_row = tk.Frame(f_card, bg=bg_row)
                    f_row.pack(fill="x", padx=1, pady=1)
                    tk.Label(f_row, text=row[0], font=("Arial", 9, "bold"), bg=bg_row, fg="#2C3E50", width=widths[0],
                             anchor="e").pack(side="left", padx=5, pady=4)
                    tk.Label(f_row, text=row[1], font=("Arial", 9), bg=bg_row, fg="#2C3E50", width=widths[1]).pack(
                        side="left", padx=5)
                    tk.Label(f_row, text=row[2], font=("Arial", 9), bg=bg_row, fg="#7F8C8D", width=widths[2]).pack(
                        side="left", padx=5)
                    tk.Label(f_row, text=row[3], font=("Arial", 9, "italic"), bg=bg_row, fg="#5D6D7E", anchor="w").pack(
                        side="left", fill="x", expand=True, padx=5)

            def crear_tabla_tecnica(parent, titulo, cabeceras, filas, color_enfasis, totales=None):
                f_card = tk.Frame(parent, bg="#FFFFFF", bd=1, relief="solid")
                f_card.pack(fill="x", pady=10, padx=20)
                tk.Label(f_card, text=titulo.upper(), font=("Helvetica", 10, "bold"), bg="#EBEDEF", fg="#2C3E50",
                         pady=6, anchor="w", padx=15).pack(fill="x")
                f_tabla = tk.Frame(f_card, bg="#BDC3C7")
                f_tabla.pack(fill="x", padx=0, pady=0)
                anchos = [20, 15, 15, 15, 15]
                for j, h in enumerate(cabeceras):
                    tk.Label(f_tabla, text=h, font=("Arial", 9, "bold"), bg="#F2F4F4", fg="#2C3E50", width=anchos[j],
                             pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
                    f_tabla.grid_columnconfigure(j, weight=1 if j == 0 else 0)
                for i, row in enumerate(filas):
                    bg_row = "#FFFFFF" if i % 2 == 0 else "#FDFEFE"
                    for j in range(len(cabeceras)):
                        val = row[j]
                        es_numero = j > 0 and val != "-"
                        fg_color = color_enfasis if es_numero else "#2C3E50"
                        font_style = ("Arial", 9, "bold") if es_numero else ("Arial", 9)
                        tk.Label(f_tabla, text=val, font=font_style, bg=bg_row, fg=fg_color, width=anchos[j],
                                 pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)
                if totales:
                    row_idx = len(filas) + 1
                    for j, val in enumerate(totales):
                        if val != "":
                            tk.Label(f_tabla, text=val, font=("Arial", 9, "bold"), bg="#EAECEE",
                                     fg=color_enfasis if j > 0 else "#2C3E50", pady=8).grid(row=row_idx, column=j,
                                                                                            sticky="nsew", padx=1,
                                                                                            pady=1)
                        else:
                            tk.Label(f_tabla, text="", bg="#EAECEE").grid(row=row_idx, column=j, sticky="nsew", padx=1,
                                                                          pady=1)

            tk.Label(main_center, text="1. PARÁMETROS DINÁMICOS Y COEFICIENTES (Mononobe-Okabe)",
                     font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(5, 5))

            filas_angulos = [
                ("δa:", f"{delta_a:.4f}", "[grados]", "{Ángulo de fricción muro-suelo}"),
                ("β:", f"{beta:.4f}", "[grados]", "{Inclinación del respaldo del muro}"),
                ("i:", f"{alpha:.4f}", "[grados]", "{Inclinación del relleno}"),
                ("θ:", f"{theta_deg:.4f}", "[grados]", "{Ángulo inercial sísmico (arctan(Kh / 1-Kv))}")
            ]
            crear_tabla_parametros(main_center, "Ángulos para Revisión Sísmica", filas_angulos)

            filas_coef = [
                ("Kh:", f"{kh:.4f}", "-", "{Coeficiente de aceleración horizontal (0.6 * Z * Fa)}"),
                ("Kv:", f"{kv:.4f}", "-", "{Coeficiente de aceleración vertical (0.5 * Kh)}"),
                ("KAE:", f"{k_ae:.6f}", "-", "{Coeficiente de empuje activo estático (Coulomb)}"),
                ("KAD:", f"{k_ad:.6f}", "-", "{Coeficiente de empuje dinámico (Mononobe-Okabe)}")
            ]
            crear_tabla_parametros(main_center, "Coeficientes de Empuje Sísmico", filas_coef)

            tk.Label(main_center, text="2. DETERMINACIÓN DEL CENTRO DE GRAVEDAD (CG)", font=("Arial", 12, "bold"),
                     bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(20, 5))

            nivel_sel = combo_nivel.get() if combo_nivel else "Base del Muro (Global)"
            n_sel = combo_nivel.current() if combo_nivel else 0
            rf_act = self.res_fuerzas
            if "Gavion" in self.tipo_muro_actual:
                self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
                self._actualizar_sismo_gaviones_en_resultados()
                if nivel_sel == "Base del Muro (Global)":
                    rf_act = self.res_fuerzas
                    n_sel = 0
                else:
                    idx_nivel = max(0, n_sel - 1)
                    rf_act = self.res_fuerzas_gaviones[idx_nivel]
                    n_sel = idx_nivel + 1
            sum_am, sum_aym = 0, 0
            sum_as, sum_ays = 0, 0

            filas_cg_muro, filas_cg_suelo = [], []
            cabeceras_cg = ["Elemento / Figura", "b [m]", "h [m]", "Área [m²]", "y_cg [m]"]

            peso_suelo_estricto = 0.0
            Pv = 0.0

            if "Gavion" in self.tipo_muro_actual:
                v_hg = float(self.datos_geo["h_g"])
                v_bg = float(self.datos_geo["b_g"])
                z_eval = H if nivel_sel == "Base del Muro (Global)" else n_sel * v_hg
                filas_cg_muro, sum_am, ycg_muro = self._calcular_cg_muro_gaviones(z_eval)

                n_gd = int(self.datos_geo["n_gd"])
                niveles_eval_suelo = int(math.ceil(max(0.0, min(H, z_eval)) / v_hg)) if v_hg > 0 else 0
                franjas_talon_suelo = min(n_gd, max(0, niveles_eval_suelo - 1))
                for c in range(franjas_talon_suelo):
                    h_s = (c + 1) * float(self.datos_geo["h_gd"])
                    if h_s > 0:
                        a_s = v_bg * h_s
                        y_s = (H - h_s) + (h_s / 2.0)
                        sum_as += a_s
                        sum_ays += a_s * y_s
                        filas_cg_suelo.append(
                            (f"Suelo Col {c + 1}", f"{v_bg:.2f}", f"{h_s:.2f}", f"{a_s:.2f}", f"{y_s:.2f}"))
                ycg_suelo = sum_ays / sum_as if sum_as > 0 else 0

                peso_suelo_estricto = sum_as * rho_e
                wb = int(self.datos_geo["n_gd"]) * float(self.datos_geo["b_g"])
                hp_gav = z_eval + wb * math.sin(math.radians(alpha))
                Pa_gav = 0.5 * (hp_gav ** 2) * ka * rho_e
                Pv = Pa_gav * math.sin(math.radians(alpha))

            else:
                B = float(self.datos_geo["B"])
                eb = float(self.datos_geo["eb"])
                b1 = float(self.datos_geo["b1"])
                ec = float(self.datos_geo["ec"])
                be = float(self.datos_geo["be"])
                bt = float(self.datos_geo["bt"])
                bp = float(self.datos_geo["bp"])
                D = float(self.datos_suelo["d_desplante"])
                rho_f = float(self.datos_suelo["rho_f"])

                a_base = B * eb
                y_base = eb / 2.0
                if a_base > 0:
                    sum_am += a_base
                    sum_aym += a_base * y_base
                    filas_cg_muro.append(("1 (Base)", f"{B:.2f}", f"{eb:.2f}", f"{a_base:.2f}", f"{y_base:.2f}"))

                a_pf = 0.5 * b1 * H
                y_pf = eb + (H / 3.0)
                if a_pf > 0:
                    sum_am += a_pf
                    sum_aym += a_pf * y_pf
                    filas_cg_muro.append(("2 (Pant. Frontal)", f"{b1:.2f}", f"{H:.2f}", f"{a_pf:.2f}", f"{y_pf:.2f}"))

                a_pc = ec * H
                y_pc = eb + (H / 2.0)
                if a_pc > 0:
                    sum_am += a_pc
                    sum_aym += a_pc * y_pc
                    filas_cg_muro.append(("3 (Pant. Central)", f"{ec:.2f}", f"{H:.2f}", f"{a_pc:.2f}", f"{y_pc:.2f}"))

                a_esp = 0.5 * be * H
                y_esp = eb + (H / 3.0)
                if a_esp > 0:
                    sum_am += a_esp
                    sum_aym += a_esp * y_esp
                    filas_cg_muro.append(("4 (Espolón)", f"{be:.2f}", f"{H:.2f}", f"{a_esp:.2f}", f"{y_esp:.2f}"))

                ycg_muro = sum_aym / sum_am if sum_am > 0 else 0

                a_tal = bt * H
                y_tal = eb + (H / 2.0)
                if a_tal > 0:
                    sum_as += a_tal
                    sum_ays += a_tal * y_tal
                    filas_cg_suelo.append(("1 (Talón)", f"{bt:.2f}", f"{H:.2f}", f"{a_tal:.2f}", f"{y_tal:.2f}"))

                a_esps = 0.5 * be * H
                y_esps = eb + (H * 2.0 / 3.0)
                if a_esps > 0:
                    sum_as += a_esps
                    sum_ays += a_esps * y_esps
                    filas_cg_suelo.append(
                        ("2 (Espolón Suelo)", f"{be:.2f}", f"{H:.2f}", f"{a_esps:.2f}", f"{y_esps:.2f}"))

                if alpha > 0:
                    h_inc = bt * math.sin(math.radians(alpha))
                    a_inc = 0.5 * bt * h_inc
                    y_inc = eb + H + (h_inc / 3.0)
                    if a_inc > 0:
                        sum_as += a_inc
                        sum_ays += a_inc * y_inc
                        filas_cg_suelo.append(
                            ("3 (Relleno Inc.)", f"{bt:.2f}", f"{h_inc:.2f}", f"{a_inc:.2f}", f"{y_inc:.2f}"))

                h_punta = max(0.0, D - eb)
                a_pun = bp * h_punta
                y_pun = eb + (h_punta / 2.0)
                if a_pun > 0:
                    sum_as += a_pun
                    sum_ays += a_pun * y_pun
                    filas_cg_suelo.append(("4 (Punta)", f"{bp:.2f}", f"{h_punta:.2f}", f"{a_pun:.2f}", f"{y_pun:.2f}"))

                ycg_suelo = sum_ays / sum_as if sum_as > 0 else 0
                z_eval = H

            crear_tabla_tecnica(main_center, "Centro de Gravedad - Muro", cabeceras_cg, filas_cg_muro, "#2C3E50",
                                ["TOTAL MURO", "-", "-", f"{sum_am:.2f}", f"ycg: {ycg_muro:.3f}"])
            if filas_cg_suelo:
                crear_tabla_tecnica(main_center, "Centro de Gravedad - Suelo Estabilizante", cabeceras_cg,
                                    filas_cg_suelo, "#2C3E50",
                                    ["TOTAL SUELO", "-", "-", f"{sum_as:.2f}", f"ycg: {ycg_suelo:.3f}"])

            tk.Label(main_center, text="3. FUERZAS Y MOMENTOS INDUCIDOS POR SISMO", font=("Arial", 12, "bold"),
                     bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(20, 5))

            eae = 0.5 * rho_e * (z_eval ** 2) * k_ae
            ead = 0.5 * rho_e * (z_eval ** 2) * k_ad
            df = max(0, ead - eae)

            FDC_val = rf_act.get("FDC", 0.0)
            FEV_val = rf_act.get("FEV", 0.0)

            fpir = (FDC_val + FEV_val) * kh
            mpir = ((FDC_val * ycg_muro) + (FEV_val * ycg_suelo)) * kh

            if "Gavion" in self.tipo_muro_actual:
                brazo_pae = z_eval
            else:
                brazo_pae = H + float(self.datos_geo["eb"])

            mpae = df * (2 / 3) * brazo_pae

            rf_act.update({"FPAE": df, "MPAE": mpae, "FPIR": fpir, "MPIR": mpir})

            filas_dinamicas = [
                ("EAE", f"{eae:.4f}", "[kN/m]", "{Empuje activo estático Coulomb}"),
                ("Eae", f"{ead:.4f}", "[kN/m]", "{Empuje activo total dinámico Mononobe-Okabe}"),
                ("ΔEae", f"{df:.4f}", "[kN/m]", "{Incremento dinámico (Eae - EAE)}")
            ]
            crear_tabla_parametros(main_center, "Empujes de Tierra Dinámicos", filas_dinamicas)

            cabeceras_fuerzas = ["Componente", "Variable", "Fuerza [kN]", "Momento [kNm]"]
            filas_fuerzas_sismo = [
                ("Empuje de Inercia del Muro (PIR)", "Masa * Kh", f"{fpir:.3f}", f"{mpir:.3f}"),
                ("Incremento Dinámico del Suelo (PAE)", "ΔEae", f"{df:.3f}", f"{mpae:.3f}")
            ]
            crear_tabla_tecnica(main_center, "Fuerzas Desestabilizantes Adicionales (Sismo)", cabeceras_fuerzas,
                                filas_fuerzas_sismo, "#C0392B", None)

            scrollable_frame.update_idletasks()
            canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all"))

        if combo_nivel: combo_nivel.bind("<<ComboboxSelected>>", actualizar_tablas_sismo)
        actualizar_tablas_sismo()

    # ==========================================
    # 9.5. PESTAÑA DE TABLAS NORMATIVAS SÍSMICAS
    # ==========================================
    def ir_a_diseno_sismico(self):
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="TABLAS DE REFERENCIA NORMATIVA", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER,
                 fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="FACTORES LRFD Y ASD (SÍSMICO)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER,
                 fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER AL DISEÑO SÍSMICO", command=self.ir_a_estabilidad_sismo_asd, bg="#7f8c8d",
                  fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=15, pady=5).pack(
            side="left", padx=10)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        main_frame = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        main_frame.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window(
            (self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0), window=main_frame,
            anchor="n")

        def on_canvas_configure(event):
            canvas_scroll.itemconfig(canvas_window, width=event.width)

        canvas_scroll.bind("<Configure>", on_canvas_configure)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel(event):
            canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel)

        center_f = tk.Frame(main_frame, bg=COLOR_FONDO)
        center_f.pack(expand=True, fill="both", padx=50, pady=20)

        HEAD_F = ("Arial", 9, "bold")
        CELL_F = ("Arial", 9)
        WIDTH_CELL = 12

        tk.Label(center_f, text="TABLA DE FACTORES ASD", font=("Arial", 12, "bold"), bg=COLOR_FONDO,
                 fg=COLOR_TEXTO).pack(pady=10)
        f_asd_table = tk.Frame(center_f, bg="white", bd=1, relief="solid")
        f_asd_table.pack(pady=5, anchor="center")
        headers_asd = ["CONDICIÓN", "CONSTRUCCIÓN", "ESTÁTICO", "SISMO", "PSEUDO ESTÁTICO"]
        data_asd = [
            ("Deslizamiento", "1.60", "1.60", "Diseño", "1.05"),
            ("Volcamiento", ">= 3.00", ">= 3.00", "Diseño", ">= 2.00"),
            ("Excentricidad", "<= 1/6", "<= 1/6", "Diseño", "<= 1/4"),
            ("Estabilidad (Larga)", "1.20", "1.50", "Diseño", "1.05"),
            ("Estabilidad (Corta)", "1.20", "1.30", "50% Diseño", "1.00")
        ]
        for j, h in enumerate(headers_asd): tk.Label(f_asd_table, text=h, bg="#EBEDEF", font=HEAD_F, width=18,
                                                     pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
        for i, row in enumerate(data_asd):
            bg_row = "#F8F9FA" if i % 2 == 0 else "#FFFFFF"
            for j, val in enumerate(row): tk.Label(f_asd_table, text=val, bg=bg_row, font=CELL_F, pady=5).grid(
                row=i + 1, column=j, sticky="nsew", padx=1, pady=1)

        tk.Label(center_f, text="TABLAS DE COMBINACIONES LRFD (AASHTO)", font=("Arial", 12, "bold"), bg=COLOR_FONDO,
                 fg=COLOR_TEXTO).pack(pady=(20, 10))

        head_lrfd = ["Caso", "DC", "EH", "EV", "LLh", "LLv", "EQ PAE", "EQ PIR"]

        def crear_tabla_lrfd(parent, titulo, data):
            f_cont = tk.Frame(parent, bg=COLOR_FONDO)
            f_cont.pack(pady=10)
            tk.Label(f_cont, text=titulo, font=("Arial", 10, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(anchor="w")
            f_tab = tk.Frame(f_cont, bg="white", bd=1, relief="solid")
            f_tab.pack()
            for j, h in enumerate(head_lrfd): tk.Label(f_tab, text=h, bg="#EBEDEF", width=WIDTH_CELL, font=HEAD_F,
                                                       pady=6).grid(row=0, column=j, padx=1, pady=1, sticky="nsew")
            for i, r in enumerate(data):
                bg_row = "#F8F9FA" if i % 2 == 0 else "#FFFFFF"
                for j, v in enumerate(r):
                    tk.Label(f_tab, text=f"{v:.2f}" if isinstance(v, float) else v, bg=bg_row, font=CELL_F,
                             pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)

        data_ext = [("1", 1.00, 1.00, 1.00, 0.00, 0.00, 0.50, 1.00), ("2", 1.00, 1.00, 1.00, 0.00, 0.00, 1.00, 0.50),
                    ("3", 1.00, 1.00, 1.00, 1.00, 0.00, 0.50, 1.00), ("4", 1.00, 1.00, 1.00, 1.00, 0.00, 1.00, 0.50),
                    ("5", 1.00, 1.00, 1.00, 1.00, 1.00, 0.50, 1.00), ("6", 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.50)]
        crear_tabla_lrfd(center_f, "Extreme Event I", data_ext)

    # ==========================================
    # 10. PESTAÑA DE ESTABILIDAD SISMO ASD
    # ==========================================
    def ir_a_estabilidad_sismo_asd(self):
        self._volver_pestana_anterior = self.ir_a_estabilidad_sismo_asd
        if "Gavion" in self.tipo_muro_actual:
            try:
                self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
                self._actualizar_sismo_gaviones_en_resultados()
            except Exception:
                from tkinter import messagebox
                messagebox.showwarning("Atención", "Debe calcular la revisión sísmica primero.")
                return
        elif not hasattr(self, 'res_fuerzas') or "FPAE" not in self.res_fuerzas:
            from tkinter import messagebox
            messagebox.showwarning("Atención", "Debe calcular la revisión sísmica primero.")
            return

        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO SÍSMICO", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(
            pady=(15, 0))
        tk.Label(header, text="DISEÑO ASD/LRFD (SÍSMICO)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER,
                 fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A REV. SÍSMICA", command=self.ir_a_revision_sismica, bg="#7f8c8d",
                  fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(
            side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior),
                  bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10,
                  pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white",
                  font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)

        if self.tipo_muro_actual == "Voladizo":
            tk.Button(btn_center, text="SIGUIENTE: MOMENTOS Y CORTANTES DE DISEÑO (PANTALLA) >",
                      command=self.ir_a_ingreso_esfuerzos,
                      bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"),
                      relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        else:
            tk.Button(btn_center, text="📄 GENERAR INFORME PDF", command=self.generar_informe_pdf, bg="#8e44ad",
                      fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(
                side="left", padx=5)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)
        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        self.scrollable_frame = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        self.scrollable_frame.bind("<Configure>",
                                   lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window(
            (self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0),
            window=self.scrollable_frame, anchor="n")

        def on_canvas_configure(e):
            canvas_scroll.itemconfig(canvas_window, width=e.width)

        canvas_scroll.bind("<Configure>", on_canvas_configure)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel(event):
            canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel)

        top_controls = tk.Frame(self.scrollable_frame, bg=COLOR_FONDO)
        top_controls.pack(expand=True, fill="x", padx=50, pady=(20, 0))

        f_combo = tk.Frame(top_controls, bg=COLOR_FONDO)
        f_combo.pack(expand=True)

        from tkinter import ttk
        if "Gavion" in self.tipo_muro_actual:
            tk.Label(f_combo, text="Nivel:", bg=COLOR_FONDO, font=("Arial", 10, "bold"), fg=COLOR_TEXTO).pack(
                side="left")
            opciones_niveles = ["Base del Muro (Global)"] + [d["Nivel"] for d in self.res_fuerzas_gaviones]
            self.combo_nivel = ttk.Combobox(f_combo, values=opciones_niveles, state="readonly", width=40)
            self.combo_nivel.current(0)
            self.combo_nivel.pack(side="left", padx=5)
            self.combo_nivel.bind("<<ComboboxSelected>>", self.actualizar_dashboard_sismo)
        else:
            self.combo_nivel = None

        tk.Label(f_combo, text=" |  Vista de Resultados:", bg=COLOR_FONDO, font=("Arial", 10, "bold"),
                 fg=COLOR_TEXTO).pack(side="left", padx=(10, 5))
        self.combo_modo = ttk.Combobox(f_combo, values=["1. Diseño ASD Sísmico", "2. Diseño LRFD Sísmico",
                                                        "3. Desglose Fuerzas"], state="readonly", width=30)
        self.combo_modo.current(0)
        self.combo_modo.pack(side="left", padx=5)
        self.combo_modo.bind("<<ComboboxSelected>>", self.actualizar_dashboard_sismo)

        tk.Button(f_combo, text="VER TABLAS NORMATIVAS", command=self.ir_a_diseno_sismico, bg="#34495E", fg="white",
                  font=("Arial", 9, "bold"), relief="flat", cursor="hand2", padx=10).pack(side="left", padx=15)
        if "Gavion" in self.tipo_muro_actual:
            tk.Button(f_combo, text="RESUMEN DE NIVELES", command=self.ir_a_resumen_niveles_gaviones_sismico,
                      bg="#2471A3", fg="white", font=("Arial", 9, "bold"), relief="flat",
                      cursor="hand2", padx=10).pack(side="left", padx=(0, 15))

        self.main_dashboard = tk.Frame(self.scrollable_frame, bg=COLOR_FONDO)
        self.main_dashboard.pack(expand=True, fill="both", padx=50, pady=10)

        self.actualizar_dashboard_sismo()

    def actualizar_dashboard_sismo(self, event=None):
        for w in self.main_dashboard.winfo_children(): w.destroy()
        import math

        try:
            nivel_idx = self.combo_nivel.current() if self.combo_nivel else 0
            nivel_sel = self.combo_nivel.get() if self.combo_nivel else "Base del Muro (Global)"
            es_base_global_gavion = False
            if "Gavion" in self.tipo_muro_actual:
                if not getattr(self, "res_fuerzas_gaviones", None):
                    self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
                self._actualizar_sismo_gaviones_en_resultados()
                es_base_global_gavion = nivel_sel == "Base del Muro (Global)"
                if es_base_global_gavion:
                    rf = self.res_fuerzas
                else:
                    rf = self.res_fuerzas_gaviones[max(0, nivel_idx - 1)]
            else:
                rf = self.res_fuerzas

            Bval = float(rf["Bval"]) if "Bval" in rf else float(
                self.datos_geo["B_total"] if "Gavion" in self.tipo_muro_actual else self.datos_geo["B"]
            )
            FDC = rf.get("FDC", 0.0)
            MDC = rf.get("MDC", 0.0)
            FEV = rf.get("FEV", 0.0)
            MEV = rf.get("MEV", 0.0)
            FEH = rf.get("FEH", 0.0)
            MEH = rf.get("MEH", 0.0)
            FPp = rf.get("FPp", 0.0)
            MPp = rf.get("MPp", 0.0)

            FLLH = rf.get("FLLH", 0.0)
            MLLH = rf.get("MLLH", 0.0)
            FLLV = rf.get("FLLV", 0.0)
            MLLV = rf.get("MLLV", 0.0)

            FPAE = rf.get("FPAE", 0.0)
            MPAE = rf.get("MPAE", 0.0)
            FPIR = rf.get("FPIR", 0.0)
            MPIR = rf.get("MPIR", 0.0)

            h_prima_val = float(rf["h_prima"]) if "h_prima" in rf else float(self.datos_geo["H"])
            heq_val = float(rf["heq"]) if "heq" in rf else self._calcular_heq_desde_altura()

            phi_e_val = float(self.datos_suelo["phi_e"])
            c_f_val = float(self.datos_suelo["c_f"])
            phi_f_v = float(self.datos_suelo["phi_f"])
            ug_gavion = float(self.datos_suelo.get("ug", 0.80))

            qADM = float(self.datos_suelo["qu"]) * 9.81 * 10 * float(self.datos_suelo["phi_qu"])

        except Exception as e:
            tk.Label(self.main_dashboard, text=f"Error recuperando datos: {e}", fg="red", font=("Arial", 12)).pack()
            return

        modo = self.combo_modo.get()

        def crear_tabla_parametros(parent, titulo, filas, widths=None):
            tk.Label(parent, text=titulo.upper(), font=("Helvetica", 11, "bold"), fg="#2980B9", bg=COLOR_FONDO).pack(
                pady=(15, 5))
            f_card = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
            f_card.pack(fill="x", padx=20, pady=2)
            if widths is None: widths = [12, 12, 8]
            for i, row in enumerate(filas):
                bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                f_row = tk.Frame(f_card, bg=bg_row)
                f_row.pack(fill="x", padx=1, pady=1)
                tk.Label(f_row, text=row[0], font=("Arial", 9, "bold"), bg=bg_row, fg="#2C3E50", width=widths[0],
                         anchor="e").pack(side="left", padx=5, pady=4)
                tk.Label(f_row, text=row[1], font=("Arial", 9), bg=bg_row, fg="#2C3E50", width=widths[1]).pack(
                    side="left", padx=5)
                tk.Label(f_row, text=row[2], font=("Arial", 9), bg=bg_row, fg="#7F8C8D", width=widths[2]).pack(
                    side="left", padx=5)
                tk.Label(f_row, text=row[3], font=("Arial", 9, "italic"), bg=bg_row, fg="#5D6D7E", anchor="w").pack(
                    side="left", fill="x", expand=True, padx=5)
                if len(row) > 4:
                    estado = row[4]
                    if estado:
                        es_cumple = str(estado).strip().lower() == "cumple"
                        color_bg = "#D5F5E3" if es_cumple else "#FADBD8"
                        color_fg = "#196F3D" if es_cumple else "#922B21"
                        tk.Label(f_row, text=estado, font=("Arial", 9, "bold"), bg=color_bg, fg=color_fg, width=12,
                                 relief="solid", bd=1).pack(side="right", padx=10, pady=2)

        if "ASD" in modo or "LRFD" in modo:
            tk.Label(self.main_dashboard, text="RESUMEN DE FUERZAS (INCLUYE SISMO)", font=("Arial", 12, "bold"),
                     bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(5, 0))
            f_borde_resumen = tk.Frame(self.main_dashboard, bg="black", bd=1)
            f_borde_resumen.pack(pady=5, fill="x", padx=20)

            datos_resumen = [
                ("Empuje Tierra (FEH)", f"{FEH:.2f} kN", "Momento (MEH)", f"{MEH:.2f} kNm", "#C0392B"),
                ("Carga Viva Horiz (FLLH)", f"{FLLH:.2f} kN", "Momento (MLLH)", f"{MLLH:.2f} kNm", "#C0392B"),
                ("Sismo Suelo (FPAE)", f"{FPAE:.2f} kN", "Momento (MPAE)", f"{MPAE:.2f} kNm", "#C0392B"),
                ("Inercia Muro (FPIR)", f"{FPIR:.2f} kN", "Momento (MPIR)", f"{MPIR:.2f} kNm", "#C0392B"),
                ("Peso Muro (FDC)", f"{FDC:.2f} kN", "Momento (MDC)", f"{MDC:.2f} kNm", "#196F3D"),
                ("Peso Suelo (FEV)", f"{FEV:.2f} kN", "Momento (MEV)", f"{MEV:.2f} kNm", "#196F3D"),
                ("Carga Viva Vert (FLLV)", f"{FLLV:.2f} kN", "Momento (MLLV)", f"{MLLV:.2f} kNm", "#196F3D"),
                ("Desplante (FPp)", f"{FPp:.2f} kN", "Momento (MPp)", f"{MPp:.2f} kNm", "#196F3D")
            ]
            for i, (l1, v1, l2, v2, color) in enumerate(datos_resumen):
                tk.Label(f_borde_resumen, text=l1, bg="#EBEDEF", font=("Arial", 9, "bold"), width=25, anchor="e",
                         padx=5, pady=3).grid(row=i, column=0, padx=1, pady=1, sticky="nsew")
                tk.Label(f_borde_resumen, text=v1, bg="white", font=("Arial", 9, "bold"), fg=color, width=15,
                         anchor="w", padx=5, pady=3).grid(row=i, column=1, padx=1, pady=1, sticky="nsew")
                tk.Label(f_borde_resumen, text=l2, bg="#EBEDEF", font=("Arial", 9, "bold"), width=25, anchor="e",
                         padx=5, pady=3).grid(row=i, column=2, padx=1, pady=1, sticky="nsew")
                tk.Label(f_borde_resumen, text=v2, bg="white", font=("Arial", 9, "bold"), fg=color, width=15,
                         anchor="w", padx=5, pady=3).grid(row=i, column=3, padx=1, pady=1, sticky="nsew")
            for col in range(4): f_borde_resumen.grid_columnconfigure(col, weight=1)

        if "ASD" in modo:
            tk.Label(self.main_dashboard, text="DISEÑO SÍSMICO ASD (Ratios de Demanda/Capacidad D/C)",
                     font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(15, 0))

            MU = MEH + MLLH + MPAE + MPIR
            MR1 = MDC + MEV + MPp
            MR2 = MR1 + MLLV
            FS_V1 = MR1 / MU if MU > 0 else 999.99
            FS_V2 = MR2 / MU if MU > 0 else 999.99

            crear_tabla_parametros(self.main_dashboard, "1. Condición de Volteo (ASD SÍSMICO)", [
                ("MU:", f"{MU:.4f}", "[kNm]", "{Momento desestabilizante total (incluye sismo)}"),
                ("MR1:", f"{MR1:.4f}", "[kNm]", "{Momento estabilizante Caso 1}"),
                ("MR2:", f"{MR2:.4f}", "[kNm]", "{Momento estabilizante Caso 2}"),
                ("FS V1:", f"{FS_V1:.4f}", "-", "{Factor de seguridad Caso 1}",
                 "Cumple" if FS_V1 >= 2.0 else "No Cumple"),
                ("FS V2:", f"{FS_V2:.4f}", "-", "{Factor de seguridad Caso 2}",
                 "Cumple" if FS_V2 >= 2.0 else "No Cumple"),
                ("FS Req:", "2.00", "-", "{Factor de seguridad requerido para VOLTEO SÍSMICO}")
            ])

            eMAX = Bval / 4.0
            FV1 = FDC + FEV
            FV2 = FV1 + FLLV
            e1 = abs((Bval / 2.0) - ((MR1 - MU) / FV1)) if FV1 > 0 else 999.99
            e2 = abs((Bval / 2.0) - ((MR2 - MU) / FV2)) if FV2 > 0 else 999.99
            DC_E1 = e1 / eMAX if eMAX > 0 else 999.99
            DC_E2 = e2 / eMAX if eMAX > 0 else 999.99

            crear_tabla_parametros(self.main_dashboard, "2. Excentricidad (eMAX < B/4) ASD SÍSMICO", [
                ("eMAX:", f"{eMAX:.4f}", "[m]", "{Excentricidad máxima permitida B/4}"),
                ("Fv1:", f"{FV1:.4f}", "[kN]", "{Fuerza vertical total Caso 1}"),
                ("Fv2:", f"{FV2:.4f}", "[kN]", "{Fuerza vertical total Caso 2 (Con LLv)}"),
                ("e1:", f"{e1:.4f}", "[m]", "{Excentricidad sísmica calculada Caso 1}"),
                ("e2:", f"{e2:.4f}", "[m]", "{Excentricidad sísmica calculada Caso 2}"),
                ("D/C E1:", f"{DC_E1:.4f}", "-", "{Ratio demanda capacidad Caso 1}",
                 "Cumple" if DC_E1 <= 1.0 else "No Cumple"),
                ("D/C E2:", f"{DC_E2:.4f}", "-", "{Ratio demanda capacidad Caso 2}",
                 "Cumple" if DC_E2 <= 1.0 else "No Cumple"),
                ("FS:", "0.167", "-", "{Factor de seguridad para EXCENTRICIDAD}")
            ])

            qu_raw = float(self.datos_suelo["qu"]) * 9.81 * 10
            phi_qu = float(self.datos_suelo["phi_qu"])
            qADM = qu_raw * phi_qu

            if "Gavion" in self.tipo_muro_actual:
                qp1 = (FV1 / Bval) * (1 - 6 * e1 / Bval) if Bval > 0 else 999.99
                qt1 = (FV1 / Bval) * (1 + 6 * e1 / Bval) if Bval > 0 else 999.99
                qp2 = (FV2 / Bval) * (1 - 6 * e2 / Bval) if Bval > 0 else 999.99
                qt2 = (FV2 / Bval) * (1 + 6 * e2 / Bval) if Bval > 0 else 999.99
            else:
                qp1 = (FV1 / Bval) * (1 + 6 * e1 / Bval) if Bval > 0 else 999.99
                qt1 = (FV1 / Bval) * (1 - 6 * e1 / Bval) if Bval > 0 else 999.99
                qp2 = (FV2 / Bval) * (1 + 6 * e2 / Bval) if Bval > 0 else 999.99
                qt2 = (FV2 / Bval) * (1 - 6 * e2 / Bval) if Bval > 0 else 999.99

            DC_P1 = qADM / qp1 if qp1 > 0 else 0
            DC_P2 = qADM / qp2 if qp2 > 0 else 0

            crear_tabla_parametros(self.main_dashboard, "3. Capacidad Portante ASD SÍSMICO", [
                ("qu:", f"{qu_raw:.4f}", "[kN/m²]", "{Capacidad última nominal del suelo}"),
                ("qADM:", f"{qADM:.4f}", "[kN/m²]", "{Esfuerzo admisible (qu * phi)}"),
                ("qp1:", f"{qp1:.4f}", "[kN/m²]", "{Carga sobre la punta Caso 1}"),
                ("qt1:", f"{qt1:.4f}", "[kN/m²]", "{Carga sobre el talón Caso 1}"),
                ("qp2:", f"{qp2:.4f}", "[kN/m²]", "{Carga sobre la punta Caso 2}"),
                ("qt2:", f"{qt2:.4f}", "[kN/m²]", "{Carga sobre el talón Caso 2}"),
                ("D/C P1:", f"{DC_P1:.4f}", "-", "{Ratio demanda capacidad portante Caso 1}",
                 "Cumple" if DC_P1 >= 1.5 else "No Cumple"),
                ("D/C P2:", f"{DC_P2:.4f}", "-", "{Ratio demanda capacidad portante Caso 2}",
                 "Cumple" if DC_P2 >= 1.5 else "No Cumple"),
                ("FS:", "1.50", "-", "{Factor de seguridad ASD Sísmico}")
            ])

            k1k2 = 2 / 3
            FU = FEH + FLLH + FPAE + FPIR
            FR1_desl = FV1 * math.tan(math.radians(k1k2 * phi_e_val)) + Bval * k1k2 * c_f_val + FPp
            FR2_desl = FV2 * math.tan(math.radians(k1k2 * phi_e_val)) + Bval * k1k2 * c_f_val + FPp

            FS_H1 = FR1_desl / FU if FU > 0 else 999.99
            FS_H2 = FR2_desl / FU if FU > 0 else 999.99

            crear_tabla_parametros(self.main_dashboard, "4. Deslizamiento ASD SÍSMICO", [
                ("k=", f"{k1k2:.4f}", "-", "{Factor de reducción de fricción y cohesión}"),
                ("FU:", f"{FU:.4f}", "[kN]", "{Fuerza desestabilizante total (incluye sismo)}"),
                ("FR1:", f"{FR1_desl:.4f}", "[kN]", "{Fuerza estabilizante Caso 1}"),
                ("FR2:", f"{FR2_desl:.4f}", "[kN]", "{Fuerza estabilizante Caso 2}"),
                ("D/C H1:", f"{FS_H1:.4f}", "-", "{Ratio demanda capacidad Caso 1}",
                 "Cumple" if FS_H1 >= 1.05 else "No Cumple"),
                ("D/C H2:", f"{FS_H2:.4f}", "-", "{Ratio demanda capacidad Caso 2}",
                 "Cumple" if FS_H2 >= 1.05 else "No Cumple"),
                ("FS:", "1.05", "-", "{Factor de seguridad ASD Sísmico para deslizamiento}")
            ])
        elif "LRFD" in modo:

            tk.Label(self.main_dashboard, text="DISEÑO SÍSMICO LRFD (Extreme Event I)", font=("Arial", 12, "bold"),
                     bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(15, 0))

            def crear_tabla_lrfd_condicion(parent, titulo, headers, data):

                if titulo: tk.Label(parent, text=titulo.upper(), font=("Helvetica", 11, "bold"), fg="#2980B9",
                                    bg=COLOR_FONDO).pack(pady=(15, 5))

                f_card = tk.Frame(parent, bg="#FFFFFF", bd=1, relief="solid")

                f_card.pack(fill="x", pady=2, padx=20)

                f_tabla = tk.Frame(f_card, bg="#BDC3C7")

                f_tabla.pack(fill="x", padx=0, pady=0)

                for j, h in enumerate(headers):
                    tk.Label(f_tabla, text=h, font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50", width=18,
                             pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)

                    f_tabla.grid_columnconfigure(j, weight=1)

                for i, row in enumerate(data):

                    bg_row = "#FFFFFF" if i % 2 == 0 else "#FDFEFE"

                    for j, val in enumerate(row):

                        fg_col = "#2C3E50"

                        font_style = ("Arial", 9)

                        if j == len(headers) - 1:

                            es_cumple = str(val).strip().lower() == "cumple"
                            color_bg_est = "#D5F5E3" if es_cumple else "#FADBD8"

                            color_fg_est = "#196F3D" if es_cumple else "#922B21"

                            tk.Label(f_tabla, text=val, font=("Arial", 9, "bold"), bg=color_bg_est, fg=color_fg_est,
                                     pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)

                        else:

                            tk.Label(f_tabla, text=val, font=font_style, bg=bg_row, fg=fg_col, pady=5).grid(row=i + 1,
                                                                                                            column=j,
                                                                                                            sticky="nsew",
                                                                                                            padx=1,
                                                                                                            pady=1)

            k_red = 2 / 3

            mu_val_fric = math.tan(math.radians(k_red * phi_f_v))

            data_ext = [

                ("1", 1.00, 1.00, 1.00, 0.00, 0.00, 0.50, 1.00),

                ("2", 1.00, 1.00, 1.00, 0.00, 0.00, 1.00, 0.50),

                ("3", 1.00, 1.00, 1.00, 1.00, 0.00, 0.50, 1.00),

                ("4", 1.00, 1.00, 1.00, 1.00, 0.00, 1.00, 0.50),

                ("5", 1.00, 1.00, 1.00, 1.00, 1.00, 0.50, 1.00),

                ("6", 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.50)

            ]

            def generate_check_data_sismo(comb_data, Bv, q_adm):

                v, e, d = [], [], []

                p_suelo, p_roca_dentro, p_roca_fuera = [], [], []


                phi_tau = 0.90

                phi_ep = 0.50

                for caso, f_DC, f_EH, f_EV, f_LLh, f_LLv, f_EQPAE, f_EQPIR in comb_data:
                    mu_val = (MEH * f_EH) + (MLLH * f_LLh) + (MPAE * f_EQPAE) + (MPIR * f_EQPIR)

                    mr_val = (MDC * f_DC) + (MEV * f_EV) + (MPp * f_EH) + (MLLV * f_LLv)

                    dc_v = mu_val / mr_val if mr_val > 0 else 999.99

                    v.append((caso, f"{mu_val:.3f}", f"{mr_val:.3f}", f"{dc_v:.3f}",
                              "Cumple" if dc_v <= 1.0 else "No Cumple"))

                    fv = (FDC * f_DC) + (FEV * f_EV) + (FLLV * f_LLv)

                    e_c = (Bv / 2.0) - ((mr_val - mu_val) / fv) if fv > 0 else 0

                    dc_e = e_c / (Bv / 4.0) if Bv > 0 else 999.9

                    e.append(
                        (caso, f"{fv:.3f}", f"{e_c:.3f}", f"{dc_e:.3f}", "Cumple" if abs(dc_e) <= 1.0 else "No Cumple"))

                    sig_v_suelo = fv / (Bv - 2 * e_c) if (Bv - 2 * e_c) > 0 else 999.9

                    dc_p_suelo = sig_v_suelo / q_adm if q_adm > 0 else 999.9

                    p_suelo.append((caso, f"{sig_v_suelo:.3f}", f"{dc_p_suelo:.3f}",
                                    "Cumple" if dc_p_suelo <= 1.0 else "No Cumple"))

                    sig_v_max_roca = (fv / Bv) * (1 + 6 * e_c / Bv) if Bv > 0 else 999.9

                    sig_v_min_roca = (fv / Bv) * (1 - 6 * e_c / Bv) if Bv > 0 else 999.9

                    dc_p_roca1 = sig_v_max_roca / q_adm if q_adm > 0 else 999.9

                    p_roca_dentro.append((caso, f"{sig_v_max_roca:.3f}", f"{sig_v_min_roca:.3f}", f"{dc_p_roca1:.3f}",
                                          "Cumple" if dc_p_roca1 <= 1.0 else "No Cumple"))

                    sig_v_max_roca2 = (2 * fv) / (3 * ((Bv / 2) - e_c)) if ((Bv / 2) - e_c) > 0 else 999.9

                    dc_p_roca2 = sig_v_max_roca2 / q_adm if q_adm > 0 else 999.9

                    p_roca_fuera.append((caso, f"{sig_v_max_roca2:.3f}", "0.000", f"{dc_p_roca2:.3f}",
                                         "Cumple" if dc_p_roca2 <= 1.0 else "No Cumple"))

                    fd = (FEH * f_EH) + (FLLH * f_LLh) + (FPAE * f_EQPAE) + (FPIR * f_EQPIR)

                    mu_contacto = mu_val_fric if (("Gavion" not in self.tipo_muro_actual) or es_base_global_gavion) else ug_gavion
                    fr1 = (fv * mu_contacto) + (Bv * c_f_val)


                    fr_t = (phi_tau * fr1) + (phi_ep * FPp * f_EH)

                    dc_d = fd / fr_t if fr_t > 0 else 999.9

                    d.append((caso, f"{fd:.3f}", f"{fr1:.3f}", f"{fr_t:.3f}", f"{dc_d:.3f}",
                              "Cumple" if dc_d <= 1.0 else "No Cumple"))

                return v, e, d, p_suelo, p_roca_dentro, p_roca_fuera

            v_ext, e_ext, d_ext, p_suelo_ext, p_roca_d_ext, p_roca_f_ext = generate_check_data_sismo(data_ext, Bval,
                                                                                                     qADM)

            crear_tabla_lrfd_condicion(self.main_dashboard, "1. REVISIÓN A LA CONDICIÓN DE VOLTEO LRFD (Sismo)",
                                       ["Extreme Event I", "MU [kNm]", "MR [kNm]", "Ratio D/C", "ESTADO"], v_ext)

            tk.Label(self.main_dashboard, text="2. REVISIÓN A LA CONDICIÓN DE EXCENTRICIDAD LRFD (SISMO)",
                     font=("Helvetica", 11, "bold"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(25, 5))

            f_exc_p = tk.Frame(self.main_dashboard, bg="#FFFFFF", bd=1, relief="solid")

            f_exc_p.pack(fill="x", padx=20, pady=2)

            tk.Label(f_exc_p, text=f"eMAX (B/4): {Bval / 4.0:.4f} m", font=("Arial", 9, "italic"), bg="#FFFFFF").pack(
                pady=5)

            crear_tabla_lrfd_condicion(self.main_dashboard, "",
                                       ["Extreme Event I", "Fv [kN]", "e [m]", "Ratio D/C", "ESTADO"], e_ext)

            tk.Label(self.main_dashboard, text="3. REVISIÓN DE LA CAPACIDAD PORTANTE LRFD (Sismo)",
                     font=("Helvetica", 11, "bold"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(25, 5))

            f_qadm = tk.Frame(self.main_dashboard, bg="#BDC3C7", bd=1, relief="solid")
            f_qadm.pack(padx=20, pady=(0, 8))
            f_qadm_row = tk.Frame(f_qadm, bg="#FFFFFF")
            f_qadm_row.pack(padx=1, pady=1)
            tk.Label(f_qadm_row, text="φqu*qu:", font=("Arial", 9, "bold"), bg="#FFFFFF", fg="#2C3E50",
                     width=12, anchor="e").pack(side="left", padx=5, pady=4)
            tk.Label(f_qadm_row, text=f"{qADM:.4f}", font=("Arial", 9), bg="#FFFFFF", fg="#2C3E50",
                     width=12).pack(side="left", padx=5)
            tk.Label(f_qadm_row, text="[kN/m²]", font=("Arial", 9), bg="#FFFFFF", fg="#7F8C8D",
                     width=8).pack(side="left", padx=5)
            tk.Label(f_qadm_row, text="{Esfuerzo admisible del suelo}", font=("Arial", 9, "italic"),
                     bg="#FFFFFF", fg="#5D6D7E", width=34, anchor="w").pack(side="left", padx=5)

            crear_tabla_lrfd_condicion(self.main_dashboard, "Cimentado sobre suelo",
                                       ["Extreme Event I", "σv [kN/m²]", "Ratio D/C", "ESTADO"], p_suelo_ext)

            crear_tabla_lrfd_condicion(self.main_dashboard, "Cimentado sobre roca (Dentro tercio central)",
                                       ["Extreme Event I", "σv max [kN/m²]", "σv min [kN/m²]", "Ratio D/C", "ESTADO"],
                                       p_roca_d_ext)

            crear_tabla_lrfd_condicion(self.main_dashboard, "Cimentado sobre roca (Fuera tercio central)",
                                       ["Extreme Event I", "σv max [kN/m²]", "σv min [kN/m²]", "Ratio D/C", "ESTADO"],
                                       p_roca_f_ext)

            crear_tabla_lrfd_condicion(self.main_dashboard, "4. REVISIÓN DE DESLIZAMIENTO LRFD (Sismo)",
                                       ["Extreme Event I", "Fd [kN]", "FR1 [kN]", "FRT [kN]", "Ratio D/C", "ESTADO"],
                                       d_ext)

        elif "Desglose" in modo:
            tk.Label(self.main_dashboard, text="DESGLOSE MATEMÁTICO DE FUERZAS ESTÁTICAS Y SÍSMICAS",
                     font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(10, 0))

            def crear_tabla_tecnica(parent, titulo, cabeceras, filas, color_enfasis, totales=None, anchos=None):
                f_card = tk.Frame(parent, bg="#FFFFFF", bd=1, relief="solid")
                f_card.pack(fill="x", pady=10, padx=20)
                lbl_tit = tk.Label(f_card, text=titulo.upper(), font=("Helvetica", 10, "bold"), bg="#EBEDEF",
                                   fg="#2C3E50", pady=6, anchor="w", padx=15)
                lbl_tit.pack(fill="x")
                f_tabla = tk.Frame(f_card, bg="#BDC3C7")
                f_tabla.pack(fill="x", padx=0, pady=0)
                if not anchos: anchos = [15] * len(cabeceras); anchos[0] = 35
                for j, h in enumerate(cabeceras):
                    tk.Label(f_tabla, text=h, font=("Arial", 9, "bold"), bg="#F2F4F4", fg="#2C3E50", width=anchos[j],
                             pady=6).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
                    f_tabla.grid_columnconfigure(j, weight=1 if j == 0 else 0)
                for i, row in enumerate(filas):
                    bg_row = "#FFFFFF" if i % 2 == 0 else "#FDFEFE"
                    for j in range(len(cabeceras)):
                        val = row[j]
                        es_numero = j > 0 and val != "-"
                        fg_color = color_enfasis if es_numero else "#2C3E50"
                        font_style = ("Arial", 9, "bold") if es_numero else ("Arial", 9)
                        tk.Label(f_tabla, text=val, font=font_style, bg=bg_row, fg=fg_color, width=anchos[j],
                                 pady=5).grid(row=i + 1, column=j, sticky="nsew", padx=1, pady=1)
                if totales:
                    row_idx = len(filas) + 1
                    for j, val in enumerate(totales):
                        if val != "":
                            tk.Label(f_tabla, text=val, font=("Arial", 9, "bold"), bg="#EAECEE",
                                     fg=color_enfasis if j > 0 else "#2C3E50", pady=8).grid(row=row_idx, column=j,
                                                                                            sticky="nsew", padx=1,
                                                                                            pady=1)
                        else:
                            tk.Label(f_tabla, text="", bg="#EAECEE").grid(row=row_idx, column=j, sticky="nsew", padx=1,
                                                                          pady=1)

            cabeceras_desest = ["Componente", "Variable", "Fuerza [kN]", "Momento [kNm]"]
            filas_desest = [("Empuje de Tierra Activo", f"H'={h_prima_val:.2f}m", f"{FEH:.2f}", f"{MEH:.2f}"),
                            ("Carga Viva Horizontal", f"Heq={heq_val:.4f}m", f"{FLLH:.2f}", f"{MLLH:.2f}")]
            crear_tabla_tecnica(self.main_dashboard, "Fuerzas de Empuje y Sobrecarga", cabeceras_desest, filas_desest,
                                "#C0392B", ["TOTAL DESESTABILIZANTE", "", f"{FEH + FLLH:.2f}", f"{MEH + MLLH:.2f}"],
                                [35, 15, 15, 15])

            cabeceras_est = ["Elemento", "Fuerza [kN]", "Momento [kNm]"]
            filas_est = [("Peso Propio Muro (FDC)", f"{FDC:.2f}", f"{MDC:.2f}"),
                         ("Peso Suelo Estabilizante (FEV)", f"{FEV:.2f}", f"{MEV:.2f}")]
            if FLLV > 0: filas_est.append(("Carga Viva Vertical (FLLV)", f"{FLLV:.2f}", f"{MLLV:.2f}"))
            if FPp > 0: filas_est.append(("Desplante Terreno (FPp)", f"{FPp:.2f}", f"{MPp:.2f}"))
            crear_tabla_tecnica(self.main_dashboard, "Fuerzas Estabilizantes (Estáticas)", cabeceras_est, filas_est,
                                "#196F3D", None, [45, 20, 20])

            filas_sismo = [("Empuje de Tierra (Dinámico PAE)", f"-", f"{FPAE:.2f}", f"{MPAE:.2f}"),
                           ("Fuerza de Inercia Muro (PIR)", f"-", f"{FPIR:.2f}", f"{MPIR:.2f}")]
            crear_tabla_tecnica(self.main_dashboard, "Fuerzas Adicionales por Sismo (EEI)", cabeceras_desest,
                                filas_sismo, "#C0392B", None, [35, 15, 15, 15])


# ==========================================
    # 12. MÓDULO DE MOMENTOS Y CORTANTES
    # ==========================================
    def ir_a_ingreso_esfuerzos(self):
        self._volver_pestana_anterior = self.ir_a_ingreso_esfuerzos
        self.limpiar_contenedor()

        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE MOMENTOS Y CORTANTES", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="DETERMINACIÓN DE MOMENTOS Y CORTANTES DE DISEÑO (PANTALLA)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER AL DISEÑO SÍSMICO", command=self.ir_a_estabilidad_sismo_asd, bg="#7f8c8d",
                  fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(
            side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior),
                  bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10,
                  pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white",
                  font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="SIGUIENTE: MOMENTOS Y CORTANTES DE DISEÑO (TALÓN) >",
                  command=self.ir_a_diseno_zapata_talon, bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"),
                  relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        cuerpo = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        cuerpo.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0), window=cuerpo, anchor="n")

        def on_canvas_resize(e): canvas_scroll.coords(canvas_window, (e.width // 2, 0))
        canvas_scroll.bind("<Configure>", on_canvas_resize)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_esf(event):
            try: canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except: pass
        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_esf)

        top_controls = tk.Frame(cuerpo, bg=COLOR_FONDO)
        top_controls.pack(expand=True, fill="x", padx=40, pady=(20, 0))
        f_combo = tk.Frame(top_controls, bg=COLOR_FONDO)
        f_combo.pack(expand=True)

        from tkinter import ttk
        tk.Label(f_combo, text=" |  Vista de Resultados:", bg=COLOR_FONDO, font=("Arial", 10, "bold"), fg=COLOR_TEXTO).pack(side="left", padx=(10, 5))

        opciones_vista = [
            "1. Diagramas de las fuerzas actuantes",
            "2. Diagramas de momento y cortante (Desglosado)",
            "3. Diagramas de momento y cortante de diseño"
        ]
        self.combo_esfuerzos = ttk.Combobox(f_combo, values=opciones_vista, state="readonly", width=45)
        self.combo_esfuerzos.current(0)
        self.combo_esfuerzos.pack(side="left", padx=5)

        self.main_esfuerzos = tk.Frame(cuerpo, bg=COLOR_FONDO)
        self.main_esfuerzos.pack(fill="both", expand=True, padx=40, pady=10)

        self.combo_esfuerzos.bind("<<ComboboxSelected>>", self.actualizar_dashboard_esfuerzos)
        self.actualizar_dashboard_esfuerzos()

    def actualizar_dashboard_esfuerzos(self, event=None):
        for w in self.main_esfuerzos.winfo_children(): w.destroy()
        modo = self.combo_esfuerzos.get()
        import math

        try:
            H = float(self.datos_geo["H"])
            ka = float(self.datos_suelo["ka"])
            gamma_E = float(self.datos_suelo["rho_e"])
            gamma_M = float(self.datos_suelo["rho_muro"])
            heq = self._actualizar_heq_automatico()
            bt = float(self.datos_geo["bt"])
            ec = float(self.datos_geo["ec"])
            b_pan = float(self.datos_geo["b1"])

            z_val = float(self.datos_suelo["z"])
            fa_val = float(self.datos_suelo["Fa"])
            kh = 0.6 * z_val * fa_val

            rf_base = getattr(self, 'res_fuerzas', {})
            F_PAE = float(rf_base["FPAE"])
        except Exception as e:
            tk.Label(self.main_esfuerzos, text=f"Complete primero el cálculo sísmico y geométrico. ({e})",
                     fg="red", font=("Arial", 11), bg=COLOR_FONDO).pack(pady=20)
            return

        h = H
        intervalo = 0.1
        steps = int(round(h / intervalo))

        qLL = ka * gamma_E * heq * 1.0
        qEH = gamma_E * h * ka * 1.0
        qPAE = (2.0 * F_PAE) / h if h > 0 else 0.0

        F_PIR_EH = gamma_E * h * bt * kh * 1.0
        qPIR_EH = (2.0 * F_PIR_EH) / h if h > 0 else 0.0
        F_PIR_DC1 = (ec * h) * gamma_M * kh * 1.0
        qPIR1 = (2.0 * F_PIR_DC1) / h if h > 0 else 0.0
        F_PIR_DC2 = ((h**2 * b_pan) / (2.0 * h)) * gamma_M * kh * 1.0
        qPIR2 = (2.0 * F_PIR_DC2) / h if h > 0 else 0.0
        qPIR_DC = qPIR1 + qPIR2
        qPIR = qPIR_EH + qPIR_DC

        R_LL = qLL * h
        M_LL = qLL * h * (h / 2.0)

        R_EH = gamma_E * h * ka * 1.0 * (h / 2.0)
        M_EH = R_EH * (h / 3.0)

        R_PAE = F_PAE
        M_PAE = R_PAE * (2.0 * h / 3.0)

        R_PIR = F_PIR_EH + F_PIR_DC1 + F_PIR_DC2
        M_PIR = F_PIR_EH * (h / 3.0) + F_PIR_DC1 * (h / 3.0) + F_PIR_DC2 * (h / 3.0)

        factores_s1 = [(1.0, 1.0), (1.75, 1.50), (1.75, 1.50), (1.75, 1.50), (1.75, 1.00), (1.75, 1.50), (1.75, 1.00), (1.75, 1.50)]
        nombres_s1 = ["S (Servicio)", "1", "2", "3", "4", "5", "6", "7"]
        v_s1 = [R_LL*f[0] + R_EH*f[1] for f in factores_s1]
        m_s1 = [M_LL*f[0] + M_EH*f[1] for f in factores_s1]

        factores_ex = [(0.0, 1.0, 0.5, 1.0), (0.0, 1.0, 1.0, 0.5), (1.0, 1.0, 0.5, 1.0), (1.0, 1.0, 1.0, 0.5), (1.0, 1.0, 0.5, 1.0), (1.0, 1.0, 1.0, 0.5)]
        nombres_ex = ["1", "2", "3", "4", "5", "6"]
        v_ex = [R_LL*f[0] + R_EH*f[1] + R_PAE*f[2] + R_PIR*f[3] for f in factores_ex]
        m_ex = [M_LL*f[0] + M_EH*f[1] + M_PAE*f[2] + M_PIR*f[3] for f in factores_ex]

        max_v_s1 = max(v_s1); max_m_s1 = max(m_s1)
        max_v_ex = max(v_ex); max_m_ex = max(m_ex)

        v_diseno_final = max(max_v_s1, max_v_ex)
        m_diseno_final = max(max_m_s1, max_m_ex)

        if not hasattr(self, 'datos_esfuerzos'): self.datos_esfuerzos = {}
        self.datos_esfuerzos["vu_p"] = f"{v_diseno_final:.3f}"
        self.datos_esfuerzos["mu_p"] = f"{m_diseno_final:.3f}"

        M_s_P = M_LL + M_EH
        self.datos_esfuerzos["ms_p"] = f"{M_s_P:.3f}"

        if "1. Diagramas" in modo:

            V_F_LL = [0.0, qLL, qLL, 0.0]
            V_H_P_LL = [h, h, 0.0, 0.0]

            V_F_EH = [0.0, 0.0, qEH, 0.0]
            V_H_P_EH = [h, h, 0.0, 0.0]

            V_F_PAE = [0.0, qPAE, 0.0, 0.0]
            V_H_P_PAE = [h, h, 0.0, 0.0]

            V_F_PIR = [0.0, 0.0, qPIR, 0.0]
            V_H_P_PIR = [h, h, 0.0, 0.0]

            tk.Label(self.main_esfuerzos, text="FUERZAS ACTUANTES SOBRE LA PANTALLA", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#1F618D").pack(pady=(10, 15))

            def crear_seccion_fuerza(parent, subtitulo, variables, titulo_grafico, vector_f, vector_h, eje_x_lbl):
                f_seccion = tk.Frame(parent, bg=COLOR_FONDO)
                f_seccion.pack(fill="x", pady=10)
                tk.Label(f_seccion, text=subtitulo, font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 5))

                f_borde = tk.Frame(f_seccion, bg="#BDC3C7", bd=1, relief="solid")
                f_borde.pack(fill="x", padx=10, pady=5)
                f_tabla = tk.Frame(f_borde, bg="#FFFFFF")
                f_tabla.pack(fill="x")

                f_tabla.grid_columnconfigure(0, weight=1)
                f_tabla.grid_columnconfigure(1, weight=1)
                f_tabla.grid_columnconfigure(2, weight=1)

                for i, (nombre_var, valor_var) in enumerate(variables):
                    bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                    tk.Label(f_tabla, text=nombre_var, font=("Arial", 10, "bold"), bg=bg_row, fg="#34495E", anchor="center", padx=10, pady=6).grid(row=i, column=0, sticky="nsew", padx=1, pady=1)
                    tk.Label(f_tabla, text=f"{valor_var:.3f}", font=("Arial", 10, "bold"), bg=bg_row, fg="#2C3E50").grid(row=i, column=1, sticky="nsew", padx=1, pady=1)
                    tk.Label(f_tabla, text="kN/m", font=("Arial", 10, "bold", "italic"), bg=bg_row, fg="#2980B9").grid(row=i, column=2, sticky="nsew", padx=1, pady=1)

                try:
                    import matplotlib.pyplot as plt
                    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
                    f_grafico = tk.Frame(f_seccion, bg=COLOR_FONDO)
                    f_grafico.pack(pady=15, fill="x")

                    fig, ax = plt.subplots(figsize=(6.0, 6.5), dpi=90)
                    fig.patch.set_facecolor(COLOR_FONDO)
                    ax.set_facecolor('#FFFFFF')
                    fig.subplots_adjust(left=0.20, bottom=0.20, top=0.90, right=0.95)

                    ax.plot(vector_f, vector_h, color='darkblue', linewidth=1.8)
                    ax.spines['left'].set_color('#2C3E50')
                    ax.spines['bottom'].set_color('#2C3E50')
                    ax.spines['right'].set_color('none')
                    ax.spines['top'].set_color('none')
                    ax.grid(True, which='major', color='#D5DBDB', linestyle='-', linewidth=0.5)

                    max_v = max(vector_f) if max(vector_f) > 0 else 1.0
                    ax.set_xlim(-0.2, max_v * 1.5)
                    ax.set_ylim(-0.2, max(vector_h) * 1.1)

                    ax.set_xlabel(f"{eje_x_lbl} (kN/m)", fontsize=11, color='darkblue', fontstyle='italic', fontweight='bold', labelpad=15)
                    ax.set_ylabel("VH PP (m)", fontsize=11, color='darkblue', fontstyle='italic', fontweight='bold', rotation=0, labelpad=30)
                    ax.set_title(titulo_grafico, loc='left', fontsize=12, color='#34495E', pad=15, fontstyle='italic')

                    canvas = FigureCanvasTkAgg(fig, master=f_grafico)
                    canvas.draw()
                    canvas.get_tk_widget().pack()
                except Exception as e:
                    pass

            crear_seccion_fuerza(self.main_esfuerzos, "a. Diagrama de la carga viva - LL", [("qLL", qLL)], "Diagrama de fuerzas - LL", V_F_LL, V_H_P_LL, "VF LL")
            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=10)

            crear_seccion_fuerza(self.main_esfuerzos, "b. Diagrama del material de relleno - EH", [("qEH", qEH)], "Diagrama de fuerzas - EH", V_F_EH, V_H_P_EH, "VF EH")
            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=10)

            crear_seccion_fuerza(self.main_esfuerzos, "c. Diagrama de aporte sismico - PAE", [("qPAE", qPAE)], "Diagrama de fuerzas - PAE", V_F_PAE, V_H_P_PAE, "VF PAE")
            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=10)

            variables_pir = [("qPIR DC", qPIR_DC), ("qPIR EH", qPIR_EH), ("qPIR", qPIR)]
            crear_seccion_fuerza(self.main_esfuerzos, "d. Diagrama de aporte sismico PIR - FUERZA INERCIAL", variables_pir, "Diagrama de fuerzas - PIR", V_F_PIR, V_H_P_PIR, "VF PIR")

        elif "2. Diagramas" in modo:
            tk.Label(self.main_esfuerzos, text="DETERMINACIÓN DE CORTANTES Y MOMENTOS (DESGLOSADO)", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#1F618D").pack(pady=(10, 15))

            VH_PP = []
            VV_LL, MM_LL = [], []
            VV_EH, MM_EH = [], []
            VV_PAE, MM_PAE = [], []
            VV_PIR, MM_PIR = [], []
            V_RP, M_RP = [], []

            for i in range(steps + 1):
                x = i * intervalo
                if i == steps: x = h

                VH_PP.append(x)

                vv_ll_i = R_LL - qLL * x
                mm_ll_i = M_LL - qLL * x * (h - (x / 2.0))
                VV_LL.append(vv_ll_i)
                MM_LL.append(mm_ll_i)

                v1_eh = x * (qEH - (qEH * x) / h) + (x * qEH * x) / (2.0 * h) if h > 0 else 0.0
                vv_eh_i = R_EH - v1_eh
                VV_EH.append(vv_eh_i)
                m1_eh = (x**2 / 2.0) * (qEH - (qEH * x) / h) + (x * qEH * x**2) / (6.0 * h) if h > 0 else 0.0
                mm_eh_i = M_EH - m1_eh
                MM_EH.append(mm_eh_i)

                v1_pae = ((qPAE / h) * x) * (x / 2.0) if h > 0 else 0.0
                vv_pae_i = R_PAE - v1_pae
                VV_PAE.append(vv_pae_i)
                m1_pae = ((qPAE * h) / 2.0) * x - (qPAE / (6.0 * h)) * x**3 - ((qPAE * h**2) / 3.0) if h > 0 else 0.0
                mm_pae_i = -m1_pae
                MM_PAE.append(mm_pae_i)

                v1_pir = (qPIR_EH * x**2) / (2.0*h) + (qPIR_EH - (qPIR_EH * x) / h) * x if h > 0 else 0.0
                v2_pir = (qPIR1 * x**2) / (2.0*h) + (qPIR1 - (qPIR1 * x) / h) * x if h > 0 else 0.0
                v3_pir = (qPIR2 * x**2) / (2.0*h) + (qPIR2 - (qPIR2 * x) / h) * x if h > 0 else 0.0
                vv_pir_i = R_PIR - v1_pir - v2_pir - v3_pir
                VV_PIR.append(vv_pir_i)

                m1_pir = (qPIR_EH * x**3) / (6.0*h) + (qPIR_EH - (qPIR_EH * x) / h) * (x**2 / 2.0) if h > 0 else 0.0
                m2_pir = (qPIR1 * x**3) / (6.0*h) + (qPIR1 - (qPIR1 * x) / h) * (x**2 / 2.0) if h > 0 else 0.0
                m3_pir = (qPIR2 * x**3) / (6.0*h) + (qPIR2 - (qPIR2 * x) / h) * (x**2 / 2.0) if h > 0 else 0.0
                mm_pir_i = M_PIR - m1_pir - m2_pir - m3_pir
                MM_PIR.append(mm_pir_i)

                v_rp_i = vv_ll_i + vv_eh_i + vv_pae_i + vv_pir_i
                m_rp_i = mm_ll_i + mm_eh_i + mm_pae_i + mm_pir_i
                V_RP.append(v_rp_i)
                M_RP.append(m_rp_i)

            def crear_seccion_tramos(parent, subtitulo, variables, title_v, title_m, vec_x, vec_v, vec_m, lbl_v, lbl_m):
                f_seccion = tk.Frame(parent, bg=COLOR_FONDO)
                f_seccion.pack(fill="x", pady=10)
                tk.Label(f_seccion, text=subtitulo, font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 5))

                f_borde = tk.Frame(f_seccion, bg="#BDC3C7", bd=1, relief="solid")
                f_borde.pack(fill="x", padx=10, pady=5)
                f_tabla = tk.Frame(f_borde, bg="#FFFFFF")
                f_tabla.pack(fill="x")

                f_tabla.grid_columnconfigure(0, weight=1)
                f_tabla.grid_columnconfigure(1, weight=1)
                f_tabla.grid_columnconfigure(2, weight=1)

                for i, (nombre_var, valor_var, unidad) in enumerate(variables):
                    bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                    tk.Label(f_tabla, text=nombre_var, font=("Arial", 10, "bold"), bg=bg_row, fg="#34495E", anchor="center", padx=10, pady=6).grid(row=i, column=0, sticky="nsew", padx=1, pady=1)
                    tk.Label(f_tabla, text=f"{valor_var:.3f}", font=("Arial", 10, "bold"), bg=bg_row, fg="#2C3E50").grid(row=i, column=1, sticky="nsew", padx=1, pady=1)
                    tk.Label(f_tabla, text=unidad, font=("Arial", 10, "bold", "italic"), bg=bg_row, fg="#2980B9").grid(row=i, column=2, sticky="nsew", padx=1, pady=1)

                try:
                    import matplotlib.pyplot as plt
                    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

                    f_graficos_stem = tk.Frame(f_seccion, bg=COLOR_FONDO)
                    f_graficos_stem.pack(pady=15, fill="x")

                    fig, axs = plt.subplots(2, 1, figsize=(5.8, 11.8), dpi=95)
                    fig.patch.set_facecolor(COLOR_FONDO)
                    fig.subplots_adjust(hspace=0.22, left=0.22, right=0.95, top=0.93, bottom=0.07)

                    def ajustar_ejes_pantalla(ax, valores):
                        max_val = max(valores) if valores else 1.0
                        min_val = min(valores) if valores else 0.0
                        rango = max(abs(max_val), abs(min_val), 1.0)
                        if min_val >= 0:
                            ax.set_xlim(-0.08 * rango, max_val + 0.28 * rango)
                        elif max_val <= 0:
                            ax.set_xlim(min_val - 0.28 * rango, 0.08 * rango)
                        else:
                            ax.set_xlim(min_val - 0.22 * rango, max_val + 0.22 * rango)

                    axs[0].set_facecolor('#FFFFFF')
                    markerline, stemlines, baseline = axs[0].stem(vec_x, vec_v, linefmt='b-', basefmt='k-', orientation='horizontal')
                    plt.setp(markerline, markerfacecolor='white', markeredgecolor='darkblue', markersize=4)
                    plt.setp(stemlines, color='darkblue', linewidth=1.5)

                    axs[0].set_title(title_v, fontsize=11, color='#34495E', fontstyle='italic', pad=6)
                    axs[0].set_xlabel(lbl_v, fontsize=10, color='darkblue', fontstyle='italic', fontweight='bold')
                    axs[0].set_ylabel("VH PP (m)", fontsize=10, color='darkblue', fontstyle='italic', fontweight='bold', labelpad=10)
                    axs[0].grid(True, which='major', color='#D5DBDB', linestyle='-', linewidth=0.5)
                    axs[0].spines['top'].set_visible(False); axs[0].spines['right'].set_visible(False)
                    axs[0].spines['left'].set_position('zero')
                    axs[0].set_ylim(-0.15, max(vec_x) * 1.05)
                    if hasattr(axs[0], "set_box_aspect"):
                        axs[0].set_box_aspect(1.25)
                    ajustar_ejes_pantalla(axs[0], vec_v)

                    axs[1].set_facecolor('#FFFFFF')
                    markerline2, stemlines2, baseline2 = axs[1].stem(vec_x, vec_m, linefmt='r-', basefmt='k-', orientation='horizontal')
                    plt.setp(markerline2, markerfacecolor='white', markeredgecolor='#C0392B', markersize=4)
                    plt.setp(stemlines2, color='#C0392B', linewidth=1.5)

                    axs[1].set_title(title_m, fontsize=11, color='#34495E', fontstyle='italic', pad=6)
                    axs[1].set_xlabel(lbl_m, fontsize=10, color='#C0392B', fontstyle='italic', fontweight='bold')
                    axs[1].set_ylabel("VH PP (m)", fontsize=10, color='#C0392B', fontstyle='italic', fontweight='bold', labelpad=10)
                    axs[1].grid(True, which='major', color='#D5DBDB', linestyle='-', linewidth=0.5)
                    axs[1].spines['top'].set_visible(False); axs[1].spines['right'].set_visible(False)
                    axs[1].spines['left'].set_position('zero')
                    axs[1].set_ylim(-0.15, max(vec_x) * 1.05)
                    if hasattr(axs[1], "set_box_aspect"):
                        axs[1].set_box_aspect(1.25)
                    ajustar_ejes_pantalla(axs[1], vec_m)

                    canvas = FigureCanvasTkAgg(fig, master=f_graficos_stem)
                    canvas.draw()
                    canvas.get_tk_widget().pack()
                except Exception: pass

            var_ll = [("Reaccion de la carga viva RLL", R_LL, "kN"), ("Reaccion de momento de la carga viva MLL", M_LL, "kN*m")]
            crear_seccion_tramos(self.main_esfuerzos, "a. Diagrama de la carga viva - LL", var_ll, "Diagrama de fuerza cortante CARGA VIVA - PANTALLA", "Diagrama de momento PANTALLA", VH_PP, VV_LL, MM_LL, "VV LL (kN)", "MM LL (kN*m)")
            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=10)

            var_eh = [("Reaccion del empuje horizontal REH", R_EH, "kN"), ("Reaccion de momento del empuje horizontal MEH", M_EH, "kN*m")]
            crear_seccion_tramos(self.main_esfuerzos, "b. Diagrama del empuje horizontal - EH", var_eh, "Diagrama de fuerza cortante EMPUJE HORIZONTAL - PANTALLA", "Diagrama de momento EMPUJE HORIZONTAL - PANTALLA", VH_PP, VV_EH, MM_EH, "VV EH (kN)", "MM EH (kN*m)")
            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=10)

            var_pae = [("Reaccion del aporte sismico RPAE", R_PAE, "kN"), ("Reaccion de momento del aporte sismico MPAE", M_PAE, "kN*m")]
            crear_seccion_tramos(self.main_esfuerzos, "c. Diagrama del aporte sismico - PAE", var_pae, "Diagrama de fuerza cortante APORTE SISMICO PAE - PANTALLA", "Diagrama de momento APORTE SISMICO PAE - PANTALLA", VH_PP, VV_PAE, MM_PAE, "VV PAE (kN)", "MM PAE (kN*m)")
            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=10)

            var_pir = [("Reaccion del empuje inercial RPIR", R_PIR, "kN"), ("Reaccion de momento del empuje inercial MPIR", M_PIR, "kN*m")]
            crear_seccion_tramos(self.main_esfuerzos, "d. Diagrama del empuje inercial - PIR", var_pir, "Diagrama de fuerza cortante APORTE SISMICO PIR- PANTALLA", "Diagrama de momento APORTE SISMICO PIR- PANTALLA", VH_PP, VV_PIR, MM_PIR, "VPIR P (kN)", "MPIR P (kN*m)")
            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=10)

            var_total = [("Cortante Resultante", max(V_RP), "kN"), ("Momento Resultante", max(M_RP), "kN*m")]
            crear_seccion_tramos(self.main_esfuerzos, "e. DIAGRAMAS DE MOMENTO Y CORTANTES FINALES", var_total, "Diagrama de fuerza CORTANTE RESULTANTE - PANTALLA", "Diagrama de MOMENTO - PANTALLA", VH_PP, V_RP, M_RP, "VRP (kN)", "MRP (kN*m)")

        elif "3. Diagramas" in modo:
            tk.Label(self.main_esfuerzos, text="DETERMINACIÓN DE MOMENTOS Y CORTANTES DE DISEÑO (PANTALLA)", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#1F618D").pack(pady=(10, 20))

            tk.Label(self.main_esfuerzos, text="a. Tabla resumen de momentos y cortantes máximos", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(padx=20, pady=(5, 5))

            f_resumen = tk.Frame(self.main_esfuerzos, bg="#BDC3C7", bd=1, relief="solid")
            f_resumen.pack(fill="x", padx=40, pady=5)
            f_t = tk.Frame(f_resumen, bg="#FFFFFF"); f_t.pack(fill="x")

            headers = ["Componente", "Cortante Máx [kN]", "Momento Máx [kN*m]"]
            for j, h_txt in enumerate(headers):
                tk.Label(f_t, text=h_txt, font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=10).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
                f_t.grid_columnconfigure(j, weight=1)

            resumen = [
                ("Carga Viva (LL)", R_LL, M_LL),
                ("Empuje Tierra (EH)", R_EH, M_EH),
                ("Aporte Sísmico (PAE)", R_PAE, M_PAE),
                ("Inercia Muro (PIR)", R_PIR, M_PIR)
            ]

            for i, (n, v, m) in enumerate(resumen):
                bg = "#FFFFFF" if i%2==0 else "#F8F9FA"
                tk.Label(f_t, text=n, font=("Arial", 10, "bold"), bg=bg, fg="#34495E", pady=8).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)
                tk.Label(f_t, text=f"{v:.3f}", font=("Arial", 10), bg=bg, fg="#2C3E50").grid(row=i+1, column=1, sticky="nsew", padx=1, pady=1)
                tk.Label(f_t, text=f"{m:.3f}", font=("Arial", 10), bg=bg, fg="#2C3E50").grid(row=i+1, column=2, sticky="nsew", padx=1, pady=1)

            tk.Frame(self.main_esfuerzos, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=20)

            tk.Label(self.main_esfuerzos, text="b. Combinaciones de carga (LRFD)", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(padx=20, pady=(5, 10))

            f_combinaciones = tk.Frame(self.main_esfuerzos, bg=COLOR_FONDO)
            f_combinaciones.pack(fill="x", padx=30)

            def crear_tabla_comb(parent, titulo, nombres, vals, unit, side, max_val):
                f_c = tk.Frame(parent, bg=COLOR_FONDO)
                f_c.pack(side=side, fill="both", expand=True, padx=10)
                tk.Label(f_c, text=titulo, font=("Arial", 10, "bold"), bg=COLOR_FONDO, fg="#34495E").pack(pady=5)
                f_b = tk.Frame(f_c, bg="#BDC3C7", bd=1, relief="solid")
                f_b.pack(fill="x")
                f_tc = tk.Frame(f_b, bg="#FFFFFF")
                f_tc.pack(fill="x")

                tk.Label(f_tc, text="Caso LRFD", font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=6).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
                tk.Label(f_tc, text=f"Valor [{unit}]", font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=6).grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
                f_tc.grid_columnconfigure(0, weight=1); f_tc.grid_columnconfigure(1, weight=1)

                for i, (nom, val) in enumerate(zip(nombres, vals)):
                    bg_c = "#FFFFFF" if i%2==0 else "#F8F9FA"
                    fg_c = "#C0392B" if val == max_val else "#2C3E50"
                    font_c = ("Arial", 9, "bold") if val == max_val else ("Arial", 9)
                    tk.Label(f_tc, text=nom, font=("Arial", 9), bg=bg_c, fg="#2C3E50", pady=5).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)
                    tk.Label(f_tc, text=f"{val:.3f}", font=font_c, bg=bg_c, fg=fg_c, pady=5).grid(row=i+1, column=1, sticky="nsew", padx=1, pady=1)

            f_row1 = tk.Frame(f_combinaciones, bg=COLOR_FONDO); f_row1.pack(fill="x", pady=10)
            crear_tabla_comb(f_row1, "Combinación Cortante - Strength I", nombres_s1, v_s1, "kN", "left", max_v_s1)
            crear_tabla_comb(f_row1, "Combinación Cortante - Extreme I", nombres_ex, v_ex, "kN", "right", max_v_ex)

            f_row2 = tk.Frame(f_combinaciones, bg=COLOR_FONDO); f_row2.pack(fill="x", pady=10)
            crear_tabla_comb(f_row2, "Combinación Momento - Strength I", nombres_s1, m_s1, "kN*m", "left", max_m_s1)
            crear_tabla_comb(f_row2, "Combinación Momento - Extreme I", nombres_ex, m_ex, "kN*m", "right", max_m_ex)

            tk.Label(self.main_esfuerzos, text="c. Demandas por estado límite", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(padx=20, pady=(30, 10))
            f_demandas = tk.Frame(self.main_esfuerzos, bg="#BDC3C7", bd=1, relief="solid")
            f_demandas.pack(padx=60, pady=10)
            f_td = tk.Frame(f_demandas, bg="#FFFFFF"); f_td.pack()

            tk.Label(f_td, text="Estado Límite", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=10, width=25).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_td, text="Cortante Más Demandante [kN]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=30).grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_td, text="Momento Más Demandante [kN*m]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=30).grid(row=0, column=2, sticky="nsew", padx=1, pady=1)

            tk.Label(f_td, text="Strength 1 (Estático)", font=("Arial", 10, "bold"), bg="#FFFFFF", fg="#34495E", pady=8).grid(row=1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_td, text=f"{max_v_s1:.3f}", font=("Arial", 10), bg="#FFFFFF", fg="#2C3E50").grid(row=1, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_td, text=f"{max_m_s1:.3f}", font=("Arial", 10), bg="#FFFFFF", fg="#2C3E50").grid(row=1, column=2, sticky="nsew", padx=1, pady=1)

            tk.Label(f_td, text="Extreme Event 1 (Sísmico)", font=("Arial", 10, "bold"), bg="#F8F9FA", fg="#34495E", pady=8).grid(row=2, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_td, text=f"{max_v_ex:.3f}", font=("Arial", 10), bg="#F8F9FA", fg="#2C3E50").grid(row=2, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_td, text=f"{max_m_ex:.3f}", font=("Arial", 10), bg="#F8F9FA", fg="#2C3E50").grid(row=2, column=2, sticky="nsew", padx=1, pady=1)

            tk.Label(self.main_esfuerzos, text="d. Valores de diseño finales", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#C0392B").pack(padx=20, pady=(30, 10))
            f_final = tk.Frame(self.main_esfuerzos, bg="#BDC3C7", bd=1, relief="solid")
            f_final.pack(padx=100, pady=10)
            f_tf = tk.Frame(f_final, bg="#FFFFFF"); f_tf.pack()

            tk.Label(f_tf, text="Cortante de Diseño (Vu) [kN]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B", pady=12, width=30).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_tf, text="Momento de Diseño (Mu) [kN*m]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B", width=30).grid(row=0, column=1, sticky="nsew", padx=1, pady=1)

            tk.Label(f_tf, text=f"{v_diseno_final:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50", pady=10).grid(row=1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_tf, text=f"{m_diseno_final:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50").grid(row=1, column=1, sticky="nsew", padx=1, pady=1)

            diagrama_diseno_p = self._calcular_diagrama_pantalla_resumen()
            if diagrama_diseno_p:
                tk.Label(self.main_esfuerzos, text="e. Diagramas de diseño seleccionados", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(padx=20, pady=(30, 10))
                f_diag_diseno = tk.Frame(self.main_esfuerzos, bg=COLOR_FONDO)
                f_diag_diseno.pack(pady=5, fill="x")
                try:
                    import matplotlib.pyplot as plt
                    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
                    fig, axs = plt.subplots(2, 1, figsize=(5.8, 11.8), dpi=95)
                    fig.patch.set_facecolor(COLOR_FONDO)
                    fig.subplots_adjust(hspace=0.22, left=0.22, right=0.95, top=0.93, bottom=0.07)
                    x_vals = diagrama_diseno_p["x"]
                    v_vals = diagrama_diseno_p["v"]
                    m_vals = diagrama_diseno_p["m"]

                    def ajustar_ejes_pantalla(ax, valores, referencia=0.0):
                        max_val = max(valores) if valores else 1.0
                        min_val = min(valores) if valores else 0.0
                        max_val = max(max_val, referencia)
                        rango = max(abs(max_val), abs(min_val), 1.0)
                        if min_val >= 0:
                            ax.set_xlim(-0.06 * rango, max_val + 0.14 * rango)
                        elif max_val <= 0:
                            ax.set_xlim(min_val - 0.14 * rango, 0.06 * rango)
                        else:
                            ax.set_xlim(min_val - 0.14 * rango, max_val + 0.14 * rango)

                    axs[0].set_facecolor('#FFFFFF')
                    markerline, stemlines, baseline = axs[0].stem(x_vals, v_vals, linefmt='b-', basefmt='k-', orientation='horizontal')
                    plt.setp(markerline, markerfacecolor='white', markeredgecolor='darkblue', markersize=4)
                    plt.setp(stemlines, color='darkblue', linewidth=1.5)
                    axs[0].set_title("Diagrama de CORTANTE DE DISEÑO - PANTALLA", fontsize=11, color='#34495E', fontstyle='italic', pad=6)
                    axs[0].set_xlabel("Vu P (kN)", fontsize=10, color='darkblue', fontstyle='italic', fontweight='bold')
                    axs[0].set_ylabel("VH PP (m)", fontsize=10, color='darkblue', fontstyle='italic', fontweight='bold', labelpad=10)
                    axs[0].grid(True, which='major', color='#D5DBDB', linestyle='-', linewidth=0.5)
                    axs[0].spines['top'].set_visible(False); axs[0].spines['right'].set_visible(False)
                    axs[0].spines['left'].set_position('zero')
                    axs[0].set_ylim(-0.15, max(x_vals) * 1.05)
                    if hasattr(axs[0], "set_box_aspect"):
                        axs[0].set_box_aspect(1.25)
                    ajustar_ejes_pantalla(axs[0], v_vals, v_diseno_final)

                    axs[1].set_facecolor('#FFFFFF')
                    markerline2, stemlines2, baseline2 = axs[1].stem(x_vals, m_vals, linefmt='r-', basefmt='k-', orientation='horizontal')
                    plt.setp(markerline2, markerfacecolor='white', markeredgecolor='#C0392B', markersize=4)
                    plt.setp(stemlines2, color='#C0392B', linewidth=1.5)
                    axs[1].set_title("Diagrama de MOMENTO DE DISEÑO - PANTALLA", fontsize=11, color='#34495E', fontstyle='italic', pad=6)
                    axs[1].set_xlabel("Mu P (kN*m)", fontsize=10, color='#C0392B', fontstyle='italic', fontweight='bold')
                    axs[1].set_ylabel("VH PP (m)", fontsize=10, color='#C0392B', fontstyle='italic', fontweight='bold', labelpad=10)
                    axs[1].grid(True, which='major', color='#D5DBDB', linestyle='-', linewidth=0.5)
                    axs[1].spines['top'].set_visible(False); axs[1].spines['right'].set_visible(False)
                    axs[1].spines['left'].set_position('zero')
                    axs[1].set_ylim(-0.15, max(x_vals) * 1.05)
                    if hasattr(axs[1], "set_box_aspect"):
                        axs[1].set_box_aspect(1.25)
                    ajustar_ejes_pantalla(axs[1], m_vals, m_diseno_final)

                    canvas = FigureCanvasTkAgg(fig, master=f_diag_diseno)
                    canvas.draw()
                    canvas.get_tk_widget().pack()
                    plt.close(fig)
                except Exception:
                    tk.Label(f_diag_diseno, text="No se pudo generar el diagrama de diseño.", font=("Arial", 9, "italic"), bg=COLOR_FONDO, fg="#7f8c8d").pack(pady=5)

            tk.Label(self.main_esfuerzos, text="f. Momento de servicio", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(padx=20, pady=(30, 10))
            f_serv = tk.Frame(self.main_esfuerzos, bg="#BDC3C7", bd=1, relief="solid")
            f_serv.pack(padx=100, pady=10)
            f_ts = tk.Frame(f_serv, bg="#FFFFFF"); f_ts.pack()

            tk.Label(f_ts, text="Momento por agrietamiento (Ms P) [kN*m]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=12, width=40).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_ts, text=f"{M_s_P:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50", pady=10).grid(row=1, column=0, sticky="nsew", padx=1, pady=1)
# ==========================================
    # 13. DETERMINACIÓN DE ESFUERZOS - TALÓN
    # ==========================================
    def ir_a_diseno_zapata_talon(self):
        self._volver_pestana_anterior = self.ir_a_diseno_zapata_talon
        self.limpiar_contenedor()

        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE MOMENTOS Y CORTANTES", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="DETERMINACIÓN DE MOMENTOS Y CORTANTES DE DISEÑO (TALÓN)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A PANTALLA", command=self.ir_a_ingreso_esfuerzos, bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior), bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="SIGUIENTE: MOMENTOS Y CORTANTES DE DISEÑO (PUNTA) >", command=self.ir_a_diseno_zapata_punta, bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        cuerpo = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        cuerpo.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0), window=cuerpo, anchor="n")

        def on_canvas_resize(e): canvas_scroll.coords(canvas_window, (e.width // 2, 0))
        canvas_scroll.bind("<Configure>", on_canvas_resize)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_talon(event):
            try: canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except: pass
        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_talon)

        f_combobox = tk.Frame(cuerpo, bg=COLOR_FONDO)
        f_combobox.pack(pady=10, fill="x")

        f_combo_centrar = tk.Frame(f_combobox, bg=COLOR_FONDO)
        f_combo_centrar.pack(expand=True)

        from tkinter import ttk
        tk.Label(f_combo_centrar, text=" |  Vista de Resultados:", bg=COLOR_FONDO, font=("Arial", 10, "bold"), fg=COLOR_TEXTO).pack(side="left", padx=(10, 5))

        opciones_vista = [
            "1. Diagramas de las fuerzas actuantes",
            "2. Determinación de momentos y cortantes de diseño"
        ]
        self.combo_vista_talon = ttk.Combobox(f_combo_centrar, values=opciones_vista, state="readonly", width=55)
        self.combo_vista_talon.current(0)
        self.combo_vista_talon.pack(side="left", padx=5)

        self.main_talon_content = tk.Frame(cuerpo, bg=COLOR_FONDO)
        self.main_talon_content.pack(fill="both", expand=True)

        self.combo_vista_talon.bind("<<ComboboxSelected>>", self.actualizar_vista_talon)
        self.actualizar_vista_talon()

    def actualizar_vista_talon(self, event=None):
        for widget in self.main_talon_content.winfo_children():
            widget.destroy()

        cnt_centrado = self.main_talon_content
        vista = self.combo_vista_talon.get()

        import math
        try:
            B = float(self.datos_geo["B"])
            bt = float(self.datos_geo["bt"])
            bp = float(self.datos_geo["bp"])
            ec = float(self.datos_geo["ec"])
            b_pan = float(self.datos_geo["b1"])
            H = float(self.datos_geo["H"])
            hc = float(self.datos_geo["eb"])
            alpha_deg = float(self.datos_geo["alpha"])

            gamma_E = float(self.datos_suelo["rho_e"])
            heq = self._actualizar_heq_automatico()

            rf = getattr(self, 'res_fuerzas', {})

            M_EH = float(rf.get("MEH", 0.0))
            M_LLH = float(rf.get("MLLH", 0.0))
            M_PAE = float(rf.get("MPAE", 0.0))
            M_PIR = float(rf.get("MPIR", 0.0))

            M_DC = float(rf.get("MDC", 0.0))
            M_EV = float(rf.get("MEV", 0.0))
            M_Pp = float(rf.get("MPp", 0.0))
            M_LLV = float(rf.get("MLLV", 0.0))

            F_DC = float(rf.get("FDC", 0.0))
            F_EV = float(rf.get("FEV", 0.0))
            F_LLV = float(rf.get("FLLV", 0.0))

            M_UD = M_EH + M_LLH + M_PAE + M_PIR
            M_RD = M_DC + M_EV + M_Pp + M_LLV
            FV_D = F_DC + F_EV + F_LLV

            e_D = (B / 2.0) - ((M_RD - M_UD) / FV_D) if FV_D > 0 else 0.0

            sigma_max_D = (FV_D / B) * (1.0 + 6.0 * e_D / B) if B > 0 else 0.0
            sigma_min_D = (FV_D / B) * (1.0 - 6.0 * e_D / B) if B > 0 else 0.0

            F_To_R = ((sigma_max_D - sigma_min_D) / B) * bt + sigma_min_D if B > 0 else 0.0
            F_Po_R = ((sigma_max_D - sigma_min_D) / B) * (bt + ec + b_pan) + sigma_min_D if B > 0 else 0.0

            v_LC = [0.0, 0.0, bp, B - bt, B, B]
            v_FC = [0.0, -sigma_max_D, -F_Po_R, -F_To_R, -sigma_min_D, 0.0]

            combos_str1 = [
                (1.00, 1.00, 1.00, 1.00, 1.00, 0.0, 0.0), (0.90, 1.50, 1.00, 1.75, 1.75, 0.0, 0.0),
                (1.25, 1.50, 1.00, 1.75, 1.75, 0.0, 0.0), (0.90, 1.50, 1.35, 1.75, 1.75, 0.0, 0.0),
                (0.90, 1.00, 1.35, 1.75, 1.75, 0.0, 0.0), (1.25, 1.50, 1.35, 1.75, 1.75, 0.0, 0.0),
                (1.25, 1.00, 1.35, 0.00, 1.75, 0.0, 0.0), (1.25, 1.50, 1.00, 0.00, 1.75, 0.0, 0.0)
            ]
            combos_ext = [
                (1.00, 1.00, 1.00, 0.00, 0.00, 0.50, 1.00), (1.00, 1.00, 1.00, 0.00, 0.00, 1.00, 0.50),
                (1.00, 1.00, 1.00, 0.00, 1.00, 0.50, 1.00), (1.00, 1.00, 1.00, 0.00, 1.00, 1.00, 0.50),
                (1.00, 1.00, 1.00, 1.00, 1.00, 0.50, 1.00), (1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.50)
            ]

            def calcular_presiones(combos):
                s_max_arr, s_min_arr = [], []
                for dc, eh, ev, llv, llh, eqpae, eqpir in combos:
                    mud = M_EH*eh + M_LLH*llh + M_PAE*eqpae + M_PIR*eqpir
                    mrd = M_DC*dc + M_EV*ev + M_Pp*eh + M_LLV*llv
                    fvd = F_DC*dc + F_EV*ev + F_LLV*llv
                    e_val = (B / 2.0) - ((mrd - mud) / fvd) if fvd > 0 else 0
                    s_max = (fvd / B) * (1.0 + 6.0 * e_val / B) if B > 0 else 0
                    s_min = (fvd / B) * (1.0 - 6.0 * e_val / B) if B > 0 else 0
                    s_max_arr.append(s_max)
                    s_min_arr.append(s_min)
                return s_max_arr, s_min_arr

            s_max_str, s_min_str = calcular_presiones(combos_str1)
            s_max_ext, s_min_ext = calcular_presiones(combos_ext)

            max_str = max(s_max_str) if s_max_str else 0.0
            max_ext = max(s_max_ext) if s_max_ext else 0.0
            rige_estatica = max_str > max_ext

            if rige_estatica:
                FMoR = max_str
                CD = "Rige la condición estática"
                k = s_max_str.index(max_str) if max_str in s_max_str else 0
                FTiRD = s_min_str[k] if len(s_min_str) > k else 0.0
            else:
                FMoR = max_ext
                CD = "Rige la condición sísmica"
                k = s_max_ext.index(max_ext) if max_ext in s_max_ext else 0
                FTiRD = s_min_ext[k] if len(s_min_ext) > k else 0.0

            FToRD = ((FMoR - FTiRD) / B) * bt + FTiRD if B > 0 else 0.0

            vLTR = [0.0, 0.0, bt, bt]
            vFTR = [0.0, FToRD, FTiRD, 0.0]

            H_prime = H + hc + (bt * math.sin(math.radians(alpha_deg)))

            F_LLo_T = gamma_E * heq * 1.0
            F_EHo_T = gamma_E * H * 1.0
            F_LLi_T = gamma_E * heq * 1.0
            F_EHi_T = gamma_E * H_prime * 1.0

            S_I_ll = [c[4] for c in combos_str1[1:]]
            S_I_eh = [c[1] for c in combos_str1[1:]]
            EX_I_ll = [c[4] for c in combos_ext]
            EX_I_eh = [c[1] for c in combos_ext]

            nombres_str_full = ["S (Servicio)", "1", "2", "3", "4", "5", "6", "7"]
            nombres_ext_full = ["1", "2", "3", "4", "5", "6"]

            F_To_serv = F_LLo_T * 1.0 + F_EHo_T * 1.0
            F_To_str_vals = [F_To_serv] + [F_LLo_T * ll + F_EHo_T * eh for ll, eh in zip(S_I_ll, S_I_eh)]
            F_To_ext_vals = [F_LLo_T * ll + F_EHo_T * eh for ll, eh in zip(EX_I_ll, EX_I_eh)]

            max_FTo_str = max(F_To_str_vals[1:]) if len(F_To_str_vals)>1 else F_To_str_vals[0]
            max_FTo_ext = max(F_To_ext_vals) if F_To_ext_vals else 0.0

            F_Ti_serv = F_LLi_T * 1.0 + F_EHi_T * 1.0
            F_Ti_str_vals = [F_Ti_serv] + [F_LLi_T * ll + F_EHi_T * eh for ll, eh in zip(S_I_ll, S_I_eh)]
            F_Ti_ext_vals = [F_LLi_T * ll + F_EHi_T * eh for ll, eh in zip(EX_I_ll, EX_I_eh)]

            max_FTi_str = max(F_Ti_str_vals[1:]) if len(F_Ti_str_vals)>1 else F_Ti_str_vals[0]
            max_FTi_ext = max(F_Ti_ext_vals) if F_Ti_ext_vals else 0.0

            if rige_estatica:
                FToD = F_To_str_vals[k] if len(F_To_str_vals) > k else 0.0
                FTiD = F_Ti_str_vals[k] if len(F_Ti_str_vals) > k else 0.0
            else:
                FToD = F_To_ext_vals[k] if len(F_To_ext_vals) > k else 0.0
                FTiD = F_Ti_ext_vals[k] if len(F_Ti_ext_vals) > k else 0.0

            v_LT = [0.0, 0.0, bt, bt]
            v_FT = [0.0, -FToD, -FTiD, 0.0]

            F_FRTo = FTiD - FTiRD
            F_FRTi = FToD - FToRD

            v_LT_res = [0.0, 0.0, bt, bt]
            v_FT_res = [0.0, F_FRTi, F_FRTo, 0.0]

            if not hasattr(self, 'datos_estabilidad'): self.datos_estabilidad = {}
            self.datos_estabilidad["sigma_max_D"] = sigma_max_D
            self.datos_estabilidad["sigma_min_D"] = sigma_min_D
            self.datos_estabilidad["FMoR"] = FMoR
            self.datos_estabilidad["FTiRD"] = FTiRD
            self.datos_estabilidad["FToRD"] = FToRD
            self.datos_estabilidad["FTiD"] = FTiD
            self.datos_estabilidad["FToD"] = FToD

            def calc_esfuerzos_talon(x_val):
                if F_FRTi > 0:
                    V1 = F_FRTi * bt - F_FRTi * x_val
                    V2 = (F_FRTo - F_FRTi) * (bt / 2.0) - ((F_FRTo - F_FRTi) / (2.0 * bt)) * (x_val**2) if bt > 0 else 0
                    v_x = V1 + V2
                    M1 = -F_FRTi * (bt**2) / 2.0 + F_FRTi * bt * x_val - F_FRTi * (x_val**2) / 2.0
                    M2_1 = (F_FRTo - F_FRTi) * bt * x_val / 2.0
                    M2_2 = (F_FRTo - F_FRTi) * (x_val**3) / (6.0 * bt) if bt > 0 else 0
                    M2_3 = (F_FRTo - F_FRTi) * (bt**2) / 3.0
                    M2 = M2_1 - M2_2 - M2_3
                    m_x = M1 + M2
                else:
                    V1_1 = F_FRTi * (bt - x_val)
                    V1_2 = (F_FRTo - F_FRTi) * (bt**2 - x_val**2) / (2.0 * bt) if bt > 0 else 0
                    v_x = V1_1 + V1_2
                    M1_1 = F_FRTi * ((bt - x_val)**2) / 2.0
                    M1_2 = (F_FRTo - F_FRTi) * ((bt - x_val)**2) * (2.0 * bt + x_val) / (6.0 * bt) if bt > 0 else 0
                    m_x = -(M1_1 + M1_2)
                return v_x, m_x

            V_T = -1.0
            M_T = -1.0
            x_Vu = 0.0
            x_Mu = 0.0

            pasos_exactos = 10000
            for i in range(pasos_exactos + 1):
                x = i * (bt / pasos_exactos) if pasos_exactos > 0 else 0
                v_x, m_x = calc_esfuerzos_talon(x)
                if abs(v_x) > V_T:
                    V_T = abs(v_x)
                    x_Vu = x
                if abs(m_x) > M_T:
                    M_T = abs(m_x)
                    x_Mu = x

            if not hasattr(self, 'datos_esfuerzos'): self.datos_esfuerzos = {}
            self.datos_esfuerzos["vu_talon"] = f"{V_T:.3f}"
            self.datos_esfuerzos["mu_talon"] = f"{M_T:.3f}"

        except Exception as e:
            tk.Label(cnt_centrado, text=f"Faltan calcular las fuerzas estáticas y sísmicas. ({e})", fg="red", font=("Arial", 11)).pack(pady=20)
            return

        if "1." in vista:
            tk.Label(cnt_centrado, text="FUERZAS ACTUANTES SOBRE EL TALÓN", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(10, 20))
            tk.Label(cnt_centrado, text="a. Cimentación", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(10, 5))
            tk.Label(cnt_centrado, text="a.1. Determinación de las presiones de contacto entre la cimentación y la tierra", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 10))

            self.crear_tabla_fuerzas(cnt_centrado, [
                ("MUD", M_UD, "kN*m", "Momento último sin mayoración de cargas"),
                ("MRD", M_RD, "kN*m", "Momento resistente sin mayoración de cargas"),
                ("FVD", FV_D, "kN", "Fuerza vertical sin mayoración de cargas"),
                ("eD", e_D, "m", "Excentricidad sin mayoración de cargas"),
                ("σvmáxD", sigma_max_D, "kN/m", "Presión máxima - Sin combinación de cargas"),
                ("σvminD", sigma_min_D, "kN/m", "Presión mínima - Sin combinación de cargas"),
                ("FToR", F_To_R, "kN/m", "Fuerza de reacción producida al extremo del talón"),
                ("FPoR", F_Po_R, "kN/m", "Fuerza de reacción producida al extremo de la punta")
            ])

            self.crear_diagrama_poligono_cerrado_azul(cnt_centrado, v_LC, v_FC, "Diagrama de las cargas distribuidas - Cimentación", "vLC (m)", "vFC (kN/m)")
            tk.Frame(cnt_centrado, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=15)
            tk.Label(cnt_centrado, text="b. Talón", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(10, 5))
            tk.Label(cnt_centrado, text="b.1. Revisión de la condición que rige en el diseño", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 10))

            f_resumen_cd = tk.Frame(cnt_centrado, bg="#EAF2F8", relief="solid", bd=1)
            f_resumen_cd.pack(pady=(5, 10), padx=60, fill="x")
            tk.Label(f_resumen_cd, text=f'Fuerza de reacción máxima en la punta: {FMoR:.3f} kN/m   |   {CD}', font=("Arial", 11, "bold"), bg="#EAF2F8", fg="#1F618D").pack(pady=10)

            tk.Label(cnt_centrado, text="b.1.2. Determinación de las fuerzas actuantes sobre el talón", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(20, 10))
            self.crear_tabla_fuerzas(cnt_centrado, [
                ("FTiRD", FTiRD, "kN/m", "Fuerza de reacción máxima producida en el extremo del talón"),
                ("FToRD", FToRD, "kN/m", "Fuerza de reacción producida al inicio del talón - Junto a la pantalla")
            ])
            self.crear_diagrama_poligono_cerrado_azul(cnt_centrado, vLTR, vFTR, "Diagrama de la reacción del suelo - Talón", "vLT (m)", "vFTR (kN/m)")
            tk.Frame(cnt_centrado, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=15)

            tk.Label(cnt_centrado, text="b.2. Determinación de fuerzas verticales actuantes en la parte inicial del talón", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(10, 10))
            self.crear_tabla_fuerzas(cnt_centrado, [
                ("FLLoT", F_LLo_T, "kN/m", "Intensidad de la carga distribuida - LL"),
                ("FEHoT", F_EHo_T, "kN/m", "Intensidad de la carga distribuida - EH")
            ])

            f_combinaciones_to = tk.Frame(cnt_centrado, bg=COLOR_FONDO)
            f_combinaciones_to.pack(fill="x", padx=30, pady=10)
            self.crear_tabla_comb_lrfd(f_combinaciones_to, "Combinación Cortante - Strength I", nombres_str_full, F_To_str_vals, "kN/m", "left", max_FTo_str)
            self.crear_tabla_comb_lrfd(f_combinaciones_to, "Combinación Cortante - Extreme I", nombres_ext_full, F_To_ext_vals, "kN/m", "right", max_FTo_ext)

            self.crear_tabla_fuerzas(cnt_centrado, [("FToD", FToD, "kN/m", "Intensidad de la carga crítica de diseño - Junto a la pantalla")])
            tk.Frame(cnt_centrado, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=15)
            tk.Label(cnt_centrado, text="b.3. Determinación de fuerzas verticales actuantes en la parte final del talón", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(10, 10))

            self.crear_tabla_fuerzas(cnt_centrado, [
                ("FLLiT", F_LLi_T, "kN/m", "Intensidad de la carga distribuida - LL"),
                ("FEHiT", F_EHi_T, "kN/m", "Intensidad de la carga distribuida - EH")
            ])

            f_combinaciones_ti = tk.Frame(cnt_centrado, bg=COLOR_FONDO)
            f_combinaciones_ti.pack(fill="x", padx=30, pady=10)
            self.crear_tabla_comb_lrfd(f_combinaciones_ti, "Combinación Cortante - Strength I", nombres_str_full, F_Ti_str_vals, "kN/m", "left", max_FTi_str)
            self.crear_tabla_comb_lrfd(f_combinaciones_ti, "Combinación Cortante - Extreme I", nombres_ext_full, F_Ti_ext_vals, "kN/m", "right", max_FTi_ext)

            self.crear_tabla_fuerzas(cnt_centrado, [("FTiD", FTiD, "kN/m", "Intensidad de la carga crítica de diseño - Final - Al extremo del muro")])

            f_explicacion = tk.Frame(cnt_centrado, bg="#F4ECF7", relief="solid", bd=1)
            f_explicacion.pack(fill="x", padx=60, pady=(5, 15))
            tk.Label(f_explicacion, text="Criterio de Selección para la Carga Crítica de Diseño", font=("Arial", 11, "bold"), bg="#F4ECF7", fg="#5B2C6F").pack(pady=(10, 5))

            if rige_estatica:
                eval_txt = f"Se cumple: max(σv máx I) > max(σv máx SIS)  ➔  ({max_str:.3f} > {max_ext:.3f})"
                formula_to = f"FToD = FTo E (k={k}) = {FToD:.3f} kN/m"
                formula_ti = f"FTiD = FTi E (k={k}) = {FTiD:.3f} kN/m"
            else:
                eval_txt = f"No se cumple: max(σv máx I) < max(σv máx SIS)  ➔  ({max_str:.3f} < {max_ext:.3f})"
                formula_to = f"FToD = FTo SIS (k={k}) = {FToD:.3f} kN/m"
                formula_ti = f"FTiD = FTi SIS (k={k}) = {FTiD:.3f} kN/m"

            tk.Label(f_explicacion, text=eval_txt, font=("Arial", 10, "italic"), bg="#F4ECF7", fg="#2C3E50").pack(pady=(0, 5))
            tk.Label(f_explicacion, text=CD, font=("Arial", 10, "bold"), bg="#F4ECF7", fg="#C0392B").pack(pady=(0, 10))

            f_formulas = tk.Frame(f_explicacion, bg="#F4ECF7")
            f_formulas.pack(pady=(0, 10))
            tk.Label(f_formulas, text=formula_to, font=("Arial", 10, "bold"), bg="#F4ECF7", fg="#1F618D").pack(side="left", padx=20)
            tk.Label(f_formulas, text=formula_ti, font=("Arial", 10, "bold"), bg="#F4ECF7", fg="#1F618D").pack(side="left", padx=20)

            self.crear_diagrama_poligono_cerrado_azul(cnt_centrado, v_LT, v_FT, "Diagrama de las fuerzas verticales descendentes - Talón", "vLT (m)", "vFT D (kN/m)")
            tk.Frame(cnt_centrado, height=1, bg="#D5DBDB").pack(fill="x", padx=40, pady=15)
            tk.Label(cnt_centrado, text="b.4. Determinación de las fuerzas resultantes actuantes en el talón", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(10, 10))
            self.crear_tabla_fuerzas(cnt_centrado, [
                ("FFRTo", F_FRTo, "kN/m", "Intensidad de la fuerza resultante al extremo del talón"),
                ("FFRTi", F_FRTi, "kN/m", "Intensidad de la fuerza resultante al inicio del talón")
            ])
            self.crear_diagrama_poligono_cerrado_azul(cnt_centrado, v_LT_res, v_FT_res, "Diagrama de las cargas distribuidas resultantes - Talón", "vLT (m)", "vFRT (kN/m)")

        elif "2." in vista:
            tk.Label(cnt_centrado, text="DETERMINACIÓN DE MOMENTOS Y CORTANTES DE DISEÑO (TALÓN)", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(10, 20))
            tk.Label(cnt_centrado, text="a. Tabla de momentos y cortantes", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 5))

            f_resumen_esf = tk.Frame(cnt_centrado, bg="#BDC3C7", bd=1, relief="solid")
            f_resumen_esf.pack(fill="x", padx=100, pady=5)
            f_t_esf = tk.Frame(f_resumen_esf, bg="#FFFFFF"); f_t_esf.pack(fill="x")

            tk.Label(f_t_esf, text="Distancia L Tal [m]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=8, width=20).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_esf, text="Cortante V Tal [kN]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=25).grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_esf, text="Momento M Tal [kN*m]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=25).grid(row=0, column=2, sticky="nsew", padx=1, pady=1)
            f_t_esf.grid_columnconfigure(0, weight=1); f_t_esf.grid_columnconfigure(1, weight=1); f_t_esf.grid_columnconfigure(2, weight=1)

            L_Tal_tab = [i * 0.5 for i in range(int(math.floor(bt / 0.5)) + 1)] if bt > 0 else [0.0]
            for x_importante in [bt, x_Vu, x_Mu]:
                if not any(abs(x - x_importante) < 0.001 for x in L_Tal_tab):
                    L_Tal_tab.append(x_importante)
            L_Tal_tab.sort()

            for i, x_val in enumerate(L_Tal_tab):
                v_x, m_x = calc_esfuerzos_talon(x_val)
                bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"

                is_max_v = abs(x_val - x_Vu) < 0.001 and x_val > 0.001
                is_max_m = abs(x_val - x_Mu) < 0.001 and x_val > 0.001

                fg_row = "#C0392B" if (is_max_v or is_max_m) else "#2C3E50"
                font_row = ("Arial", 10, "bold") if (is_max_v or is_max_m) else ("Arial", 10)

                tk.Label(f_t_esf, text=f"{x_val:.3f}", font=font_row, bg=bg_row, fg=fg_row, pady=6).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)

                fg_v = "#C0392B" if is_max_v else fg_row
                tk.Label(f_t_esf, text=f"{abs(v_x):.3f}", font=font_row, bg=bg_row, fg=fg_v).grid(row=i+1, column=1, sticky="nsew", padx=1, pady=1)

                fg_m = "#C0392B" if is_max_m else fg_row
                tk.Label(f_t_esf, text=f"{abs(m_x):.3f}", font=font_row, bg=bg_row, fg=fg_m).grid(row=i+1, column=2, sticky="nsew", padx=1, pady=1)

            tk.Frame(cnt_centrado, height=10, bg=COLOR_FONDO).pack()
            tk.Label(cnt_centrado, text="b. Valores de diseño finales", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(15, 5))

            f_resumen_dis = tk.Frame(cnt_centrado, bg="#BDC3C7", bd=1, relief="solid")
            f_resumen_dis.pack(pady=5, padx=120, fill="x")
            f_t_dis = tk.Frame(f_resumen_dis, bg="#FFFFFF"); f_t_dis.pack(fill="x")

            tk.Label(f_t_dis, text="Cortante de Diseño (Vu) [kN]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B", pady=10).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_dis, text="Momento de Diseño (Mu) [kN*m]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B").grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
            f_t_dis.grid_columnconfigure(0, weight=1); f_t_dis.grid_columnconfigure(1, weight=1)

            tk.Label(f_t_dis, text=f"{V_T:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50", pady=10).grid(row=1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_dis, text=f"{M_T:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50").grid(row=1, column=1, sticky="nsew", padx=1, pady=1)

            tk.Label(cnt_centrado, text="c. Diagramas de momento y cortante", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(20, 10))

            L_Tal_plot, V_Tal_plot, M_Tal_plot = [], [], []
            pasos_plot = int(math.ceil(bt / 0.1)) if bt > 0 else 0
            for i in range(pasos_plot + 1):
                x = i * 0.1
                if x > bt: x = bt
                v_x, m_x = calc_esfuerzos_talon(x)
                L_Tal_plot.append(x)
                V_Tal_plot.append(abs(v_x))
                M_Tal_plot.append(abs(m_x))

            self.crear_diagramas_stem_talon_estilo_pantalla(cnt_centrado, L_Tal_plot, V_Tal_plot, M_Tal_plot)

    def actualizar_vista_punta(self, event=None):
        for widget in self.main_punta_content.winfo_children():
            widget.destroy()

        cnt_centrado = self.main_punta_content
        vista = self.combo_vista_punta.get()

        import math
        try:
            B = float(self.datos_geo["B"])
            bt = float(self.datos_geo["bt"])
            bp = float(self.datos_geo["bp"])
            b_pan = float(self.datos_geo["b1"])
            b_pun = bp if bp > 0 else 0.001

            d_est = getattr(self, 'datos_estabilidad', {})

            FTiRD = float(d_est.get("FTiRD", 0.0))
            FMoR = float(d_est.get("FMoR", 0.0))

            FPoRD = ((FMoR - FTiRD) / B) * (bt + b_pan) + FTiRD if B > 0 else 0.0

            def calc_esfuerzos_punta(x_dist):
                v_x = FPoRD * (b_pun - x_dist) + (FMoR - FPoRD) * (b_pun**2 - x_dist**2) / (2.0 * b_pun) if b_pun > 0 else 0.0
                m_x = FPoRD * (b_pun * x_dist - (x_dist**2)/2.0 - (b_pun**2)/2.0) + \
                      (FMoR - FPoRD) * ((b_pun * x_dist)/2.0 - (x_dist**3)/(6.0 * b_pun) - (b_pun**2)/3.0) if b_pun > 0 else 0.0
                return v_x, m_x

            v_max_val, m_max_val = calc_esfuerzos_punta(0.0)
            V_Pun_D = abs(v_max_val)
            M_Pun_D = abs(m_max_val)

            if not hasattr(self, 'datos_esfuerzos'): self.datos_esfuerzos = {}
            self.datos_esfuerzos["vu_punta"] = f"{V_Pun_D:.3f}"
            self.datos_esfuerzos["mu_punta"] = f"{M_Pun_D:.3f}"

        except Exception as e:
            tk.Label(cnt_centrado, text=f"Calcule las fuerzas en la pestaña de Talón antes. ({e})", fg="red", font=("Arial", 11)).pack(pady=20)
            return

        if "1." in vista:
            tk.Label(cnt_centrado, text="FUERZAS ACTUANTES SOBRE LA PUNTA", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(10, 20))
            tk.Label(cnt_centrado, text="c. Punta", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(10, 5))
            tk.Label(cnt_centrado, text="c.1. Determinación de fuerzas actuantes sobre la punta", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 10))

            self.crear_tabla_fuerzas(cnt_centrado, [
                ("FTiRD", FTiRD, "kN/m", "Fuerza de reacción mínima producida en el extremo del talón"),
                ("FMoR", FMoR, "kN/m", "Fuerza de reacción producida al final de la punta"),
                ("FPoRD", FPoRD, "kN/m", "Fuerza de reacción producida al inicio de la punta")
            ])

            vLP = [0.0, 0.0, -b_pun, -b_pun]
            vFPun_R = [0.0, -FPoRD, -FMoR, 0.0]

            self.crear_diagrama_poligono_cerrado_azul(cnt_centrado, vLP, vFPun_R, "Diagrama de la distribución de fuerzas - Punta", "vLP (m)", "vFPunR (kN/m)")

        elif "2." in vista:
            tk.Label(cnt_centrado, text="DETERMINACIÓN DE MOMENTOS Y CORTANTES DE DISEÑO (PUNTA)", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(10, 20))
            tk.Label(cnt_centrado, text="a. Tabla de momentos y cortantes", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 5))

            f_resumen_esf = tk.Frame(cnt_centrado, bg="#BDC3C7", bd=1, relief="solid")
            f_resumen_esf.pack(fill="x", padx=100, pady=5)
            f_t_esf = tk.Frame(f_resumen_esf, bg="#FFFFFF"); f_t_esf.pack(fill="x")

            tk.Label(f_t_esf, text="Distancia LPun [m]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=8, width=20).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_esf, text="Cortante VPun [kN]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=25).grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_esf, text="Momento MPun [kN*m]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=25).grid(row=0, column=2, sticky="nsew", padx=1, pady=1)
            f_t_esf.grid_columnconfigure(0, weight=1); f_t_esf.grid_columnconfigure(1, weight=1); f_t_esf.grid_columnconfigure(2, weight=1)

            x_vals_tab = [i * 0.2 for i in range(int(math.floor(b_pun / 0.2)) + 1)] if b_pun > 0 else [0.0]
            if not any(abs(x - b_pun) < 0.001 for x in x_vals_tab):
                x_vals_tab.append(b_pun)

            L_Pun_tab = [-x for x in x_vals_tab]
            L_Pun_tab.sort()

            for i, l_val in enumerate(L_Pun_tab):
                x_dist = abs(l_val)
                v_x, m_x = calc_esfuerzos_punta(x_dist)

                bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                es_diseno = abs(l_val) < 0.001
                fg_row = "#C0392B" if es_diseno else "#2C3E50"
                font_row = ("Arial", 10, "bold") if es_diseno else ("Arial", 10)

                tk.Label(f_t_esf, text=f"{abs(l_val):.2f}", font=font_row, bg=bg_row, fg=fg_row, pady=6).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)
                tk.Label(f_t_esf, text=f"{abs(v_x):.3f}", font=font_row, bg=bg_row, fg=fg_row).grid(row=i+1, column=1, sticky="nsew", padx=1, pady=1)
                tk.Label(f_t_esf, text=f"{abs(m_x):.3f}", font=font_row, bg=bg_row, fg=fg_row).grid(row=i+1, column=2, sticky="nsew", padx=1, pady=1)

            tk.Frame(cnt_centrado, height=10, bg=COLOR_FONDO).pack()
            tk.Label(cnt_centrado, text="b. Valores de diseño finales", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(15, 5))

            f_resumen_dis = tk.Frame(cnt_centrado, bg="#BDC3C7", bd=1, relief="solid")
            f_resumen_dis.pack(pady=5, padx=120, fill="x")
            f_t_dis = tk.Frame(f_resumen_dis, bg="#FFFFFF"); f_t_dis.pack(fill="x")

            tk.Label(f_t_dis, text="Cortante de Diseño (Vu) [kN]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B", pady=10).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_dis, text="Momento de Diseño (Mu) [kN*m]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B").grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
            f_t_dis.grid_columnconfigure(0, weight=1); f_t_dis.grid_columnconfigure(1, weight=1)

            tk.Label(f_t_dis, text=f"{V_Pun_D:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50", pady=10).grid(row=1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_dis, text=f"{M_Pun_D:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50").grid(row=1, column=1, sticky="nsew", padx=1, pady=1)

            tk.Label(cnt_centrado, text="c. Diagramas de momento y cortante", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(20, 10))

            L_Pun_plot, V_Pun_plot, M_Pun_plot = [], [], []
            pasos_plot = int(math.ceil(b_pun / 0.01)) if b_pun > 0 else 0
            for i in range(pasos_plot + 1):
                x_dist = i * 0.01
                if x_dist > b_pun: x_dist = b_pun
                if i == pasos_plot: x_dist = b_pun
                v_x, m_x = calc_esfuerzos_punta(x_dist)
                L_Pun_plot.append(-x_dist)
                V_Pun_plot.append(abs(v_x))
                M_Pun_plot.append(m_x)

            self.crear_diagramas_stem_punta(cnt_centrado, b_pun, L_Pun_plot, V_Pun_plot, M_Pun_plot)
    def crear_diagrama_poligono_cerrado_azul(self, parent, v_x, v_y, titulo, xlabel, ylabel):
        color_grafico = "#117A65" if "Cimentaci" in titulo or "Cimentacion" in titulo else "#2980B9"
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.patches import Polygon

            f_graf = tk.Frame(parent, bg=COLOR_FONDO)
            f_graf.pack(pady=15, fill="both", expand=True)

            fig, ax = plt.subplots(figsize=(8, 3.5), dpi=90)
            fig.patch.set_facecolor(COLOR_FONDO)
            ax.set_facecolor('#FFFFFF')
            fig.subplots_adjust(bottom=0.25, left=0.15, right=0.95, top=0.85)

            v_x_num = [float(x) for x in v_x]
            v_y_num = [float(y) for y in v_y]

            puntos = list(zip(v_x_num, v_y_num))
            poligono = Polygon(puntos, closed=True, facecolor=color_grafico, edgecolor=color_grafico, alpha=0.3,
                               linewidth=2, zorder=2)
            ax.add_patch(poligono)

            ax.scatter(v_x_num, v_y_num, color=color_grafico, s=30, zorder=3, facecolor='white',
                       edgecolor=color_grafico, linewidth=1.5)

            ax.axhline(0, color='black', linewidth=1.5, zorder=4)

            ax.set_title(titulo, fontsize=11, color='#34495E', fontstyle='italic', pad=10)
            ax.set_xlabel(xlabel, fontsize=10, fontweight='bold', color=color_grafico)
            ax.set_ylabel(ylabel, fontsize=10, fontweight='bold', color=color_grafico)

            ax.grid(True, linestyle='--', linewidth=0.5, color='#BDC3C7', zorder=1)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

            min_x, max_x = min(v_x_num), max(v_x_num)
            min_y, max_y = min(v_y_num), max(v_y_num)

            rango_x = abs(max_x - min_x) if abs(max_x - min_x) > 0 else 1.0
            rango_y = abs(max_y - min_y) if abs(max_y - min_y) > 0 else 10.0

            ax.set_xlim(min_x - (rango_x * 0.1), max_x + (rango_x * 0.1))
            ax.set_ylim(min_y - (rango_y * 0.2), max_y + (rango_y * 0.2))

            canvas = FigureCanvasTkAgg(fig, master=f_graf)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

        except Exception as e:
            print(f"Error al graficar polígono: {e}")

    def crear_tabla_fuerzas(self, parent, datos):
        f_borde = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
        f_borde.pack(fill="x", padx=60, pady=5)
        f_t = tk.Frame(f_borde, bg="#FFFFFF"); f_t.pack(fill="x")

        headers = ["Parámetro", "Valor", "Unidad", "Descripción"]
        for j, h_txt in enumerate(headers):
            tk.Label(f_t, text=h_txt, font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=8).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
            f_t.grid_columnconfigure(j, weight=1 if j != 3 else 2)

        for i, (p, v, u, d) in enumerate(datos):
            bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
            tk.Label(f_t, text=p, font=("Arial", 10, "bold"), bg=bg_row, fg="#34495E", pady=6).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=f"{v:.3f}", font=("Arial", 10), bg=bg_row, fg="#2C3E50").grid(row=i+1, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=u, font=("Arial", 10, "italic"), bg=bg_row, fg="#7F8C8D").grid(row=i+1, column=2, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=d, font=("Arial", 10, "italic"), bg=bg_row, fg="#5D6D7E", anchor="w", padx=10).grid(row=i+1, column=3, sticky="nsew", padx=1, pady=1)

    def crear_tabla_comb_lrfd(self, parent, titulo, nombres, vals, unit, side, max_val):
        f_c = tk.Frame(parent, bg=COLOR_FONDO)
        f_c.pack(side=side, fill="both", expand=True, padx=10)
        tk.Label(f_c, text=titulo, font=("Arial", 10, "bold"), bg=COLOR_FONDO, fg="#34495E").pack(pady=5)
        f_b = tk.Frame(f_c, bg="#BDC3C7", bd=1, relief="solid")
        f_b.pack(fill="x")
        f_tc = tk.Frame(f_b, bg="#FFFFFF")
        f_tc.pack(fill="x")

        tk.Label(f_tc, text="Caso LRFD", font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=6).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
        tk.Label(f_tc, text=f"Valor [{unit}]", font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=6).grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
        f_tc.grid_columnconfigure(0, weight=1); f_tc.grid_columnconfigure(1, weight=1)

        for i, (nom, val) in enumerate(zip(nombres, vals)):
            bg_c = "#FFFFFF" if i%2==0 else "#F8F9FA"
            if abs(val - max_val) < 0.001 and nom != "S (Servicio)":
                fg_c = "#C0392B"
                font_c = ("Arial", 9, "bold")
            else:
                fg_c = "#2C3E50"
                font_c = ("Arial", 9)

            tk.Label(f_tc, text=nom, font=("Arial", 9), bg=bg_c, fg="#2C3E50", pady=5).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_tc, text=f"{val:.3f}", font=font_c, bg=bg_c, fg=fg_c, pady=5).grid(row=i+1, column=1, sticky="nsew", padx=1, pady=1)
    def crear_diagramas_stem_talon_estilo_pantalla(self, parent, L_Tal, V_Tal, M_Tal):
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            f_graf = tk.Frame(parent, bg=COLOR_FONDO)
            f_graf.pack(pady=10, fill="x")

            fig, axs = plt.subplots(2, 1, figsize=(10, 8), dpi=85)
            fig.patch.set_facecolor(COLOR_FONDO)
            fig.subplots_adjust(bottom=0.10, left=0.10, right=0.95, top=0.95, hspace=0.4)

            axs[0].set_facecolor('#FFFFFF')
            markerline, stemlines, baseline = axs[0].stem(L_Tal, V_Tal, linefmt='-', basefmt='k-')
            plt.setp(markerline, markerfacecolor='white', markeredgecolor='darkblue', markersize=4)
            plt.setp(stemlines, color='darkblue', linewidth=1.5)

            axs[0].set_title("Diagrama de fuerza CORTANTE RESULTANTE - TALON", fontsize=11, color='#34495E', fontstyle='italic', pad=10)
            axs[0].set_xlabel("L Tal (m)", fontsize=9, fontweight='bold', color='darkblue', fontstyle='italic')
            axs[0].set_ylabel("V Tal (kN)", fontsize=9, fontweight='bold', color='darkblue', fontstyle='italic')

            axs[0].grid(True, linestyle='-', linewidth=0.5, color='#E5E7E9')
            axs[0].spines['top'].set_visible(False); axs[0].spines['right'].set_visible(False)
            axs[0].spines['bottom'].set_position('zero')

            max_x = max(L_Tal) if L_Tal and max(L_Tal) > 0 else 1.0
            axs[0].set_xlim(-0.1, max_x + 0.1)

            axs[1].set_facecolor('#FFFFFF')
            markerline2, stemlines2, baseline2 = axs[1].stem(L_Tal, M_Tal, linefmt='-', basefmt='k-')
            plt.setp(markerline2, markerfacecolor='white', markeredgecolor='#C0392B', markersize=4)
            plt.setp(stemlines2, color='#C0392B', linewidth=1.5)

            axs[1].set_title("Diagrama de MOMENTO - TALON", fontsize=11, color='#34495E', fontstyle='italic', pad=10)
            axs[1].set_xlabel("L Tal (m)", fontsize=9, fontweight='bold', color='#C0392B', fontstyle='italic')
            axs[1].set_ylabel("M Tal (kN*m)", fontsize=9, fontweight='bold', color='#C0392B', fontstyle='italic')

            axs[1].grid(True, linestyle='-', linewidth=0.5, color='#E5E7E9')
            axs[1].spines['top'].set_visible(False); axs[1].spines['right'].set_visible(False)
            axs[1].spines['bottom'].set_position('zero')
            axs[1].set_xlim(-0.1, max_x + 0.1)

            canvas3 = FigureCanvasTkAgg(fig, master=f_graf)
            canvas3.draw()
            canvas3.get_tk_widget().pack()
        except Exception: pass

    def crear_diagramas_stem_punta(self, parent, b_pun, L_Pun, V_Pun, M_Pun):
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            f_graf = tk.Frame(parent, bg=COLOR_FONDO)
            f_graf.pack(pady=10, fill="x")

            fig, axs = plt.subplots(2, 1, figsize=(10, 8), dpi=85)
            fig.patch.set_facecolor(COLOR_FONDO)
            fig.subplots_adjust(bottom=0.10, left=0.10, right=0.95, top=0.95, hspace=0.4)

            axs[0].set_facecolor('#FFFFFF')
            markerline, stemlines, baseline = axs[0].stem(L_Pun, V_Pun, linefmt='-', basefmt='k-')
            plt.setp(markerline, markerfacecolor='white', markeredgecolor='darkblue', markersize=4)
            plt.setp(stemlines, color='darkblue', linewidth=1.5)

            axs[0].set_title("Diagrama de fuerza cortante de diseño - Punta", fontsize=11, color='#34495E', fontstyle='italic', pad=10)
            axs[0].set_xlabel("LPun (m)", fontsize=9, fontweight='bold', color='darkblue', fontstyle='italic')
            axs[0].set_ylabel("VPun (kN)", fontsize=9, fontweight='bold', color='darkblue', fontstyle='italic')

            axs[0].grid(True, linestyle='-', linewidth=0.5, color='#E5E7E9')
            axs[0].spines['top'].set_visible(False); axs[0].spines['right'].set_visible(False)
            axs[0].spines['bottom'].set_position('zero')

            axs[0].set_xlim(-b_pun - 0.1, 0.1)

            axs[1].set_facecolor('#FFFFFF')
            markerline2, stemlines2, baseline2 = axs[1].stem(L_Pun, M_Pun, linefmt='-', basefmt='k-')
            plt.setp(markerline2, markerfacecolor='white', markeredgecolor='#C0392B', markersize=4)
            plt.setp(stemlines2, color='#C0392B', linewidth=1.5)

            axs[1].set_title("Diagrama de fuerza momento de diseño - Punta", fontsize=11, color='#34495E', fontstyle='italic', pad=10)
            axs[1].set_xlabel("LPun (m)", fontsize=9, fontweight='bold', color='#C0392B', fontstyle='italic')
            axs[1].set_ylabel("MPun (kN*m)", fontsize=9, fontweight='bold', color='#C0392B', fontstyle='italic')

            axs[1].grid(True, linestyle='-', linewidth=0.5, color='#E5E7E9')
            axs[1].spines['top'].set_visible(False); axs[1].spines['right'].set_visible(False)
            axs[1].spines['bottom'].set_position('zero')

            axs[1].set_xlim(-b_pun - 0.1, 0.1)

            canvas3 = FigureCanvasTkAgg(fig, master=f_graf)
            canvas3.draw()
            canvas3.get_tk_widget().pack()
        except Exception: pass

    def crear_esquema_momentos_cortantes_diseno(self, parent, datos):
        f_seccion = tk.Frame(parent, bg=COLOR_PANEL)
        f_seccion.pack(fill="x", padx=30, pady=(0, 20))

        tk.Label(
            f_seccion,
            text="Momentos y Cortantes de Diseño",
            font=("Arial", 11, "bold", "italic"),
            bg=COLOR_PANEL,
            fg="#34495E"
        ).pack(pady=(0, 10))

        f_borde = tk.Frame(f_seccion, bg="#BDC3C7", bd=1, relief="solid")
        f_borde.pack(fill="x")

        canvas = tk.Canvas(f_borde, width=1320, height=650, bg="#FFFFFF", highlightthickness=0)
        canvas.pack(fill="x", expand=True)
        canvas.bind(
            "<Configure>",
            lambda e, cv=canvas, vals=datos: self.redibujar_esquema_momentos_cortantes(cv, vals)
        )

        self.redibujar_esquema_momentos_cortantes(canvas, datos)

    def redibujar_esquema_momentos_cortantes(self, canvas, datos):
        canvas.delete("all")

        w_can = canvas.winfo_width()
        h_can = canvas.winfo_height()
        if w_can <= 1:
            w_can = 1320
        if h_can <= 1:
            h_can = 650

        margen = 18
        sep = 20
        card_w = (w_can - (margen * 2) - sep) / 2.0
        card_h = h_can - (margen * 2)
        diagramas = self._obtener_diagramas_resumen_diseno()

        self._dibujar_tarjeta_esquema(
            canvas, margen, margen, card_w, card_h,
            "Momentos de diseño", "#C0392B", "momento", datos, diagramas
        )
        self._dibujar_tarjeta_esquema(
            canvas, margen + card_w + sep, margen, card_w, card_h,
            "Cortantes de diseño", "#21618C", "cortante", datos, diagramas
        )

    def _dibujar_tarjeta_esquema(self, canvas, x, y, w, h, titulo, color, modo, datos, diagramas):
        x2 = x + w
        y2 = y + h
        canvas.create_rectangle(x, y, x2, y2, fill="#FBFCFC", outline="#D5DBDB", width=1)
        canvas.create_rectangle(x, y, x2, y + 38, fill="#F4F6F7", outline="#D5DBDB", width=1)
        canvas.create_text(x + 14, y + 19, text=titulo, anchor="w",
                           font=("Arial", 10, "bold"), fill="#2C3E50")

        perfil, ancho_total, alto_total = self._obtener_perfil_muro_esquematico()
        if not perfil or ancho_total <= 0 or alto_total <= 0:
            canvas.create_text((x + x2) / 2, (y + y2) / 2, text="Geometria no disponible",
                               font=("Arial", 10, "italic"), fill="#7F8C8D")
            return

        refs = perfil["referencias"]
        serie_key = "m" if modo == "momento" else "v"

        zona_x1 = x + 22
        zona_x2 = x + (w * 0.70)
        zona_w = zona_x2 - zona_x1
        zona_pantalla_y1 = y + 56
        zona_pantalla_y2 = y + (h * 0.50)
        zona_zapata_y1 = y + (h * 0.56)
        zona_zapata_y2 = y + h - 54

        canvas.create_line(zona_x1, zona_zapata_y1 - 16, zona_x2, zona_zapata_y1 - 16,
                           fill="#E5E7E9", width=1)

        tallo = perfil["tallo"]
        min_tx = min(px for px, _ in tallo)
        max_tx = max(px for px, _ in tallo)
        y_base_geo = refs["y_base_superior"]
        altura_pantalla = refs["altura_pantalla"]
        ancho_tallo = max(max_tx - min_tx, 0.10)
        escala_pantalla = min((zona_pantalla_y2 - zona_pantalla_y1 - 16) / max(altura_pantalla, 0.10),
                              (zona_w * 0.34) / ancho_tallo)
        escala_pantalla = max(1.0, escala_pantalla)
        x_tallo = zona_x1 + (zona_w * 0.20)
        y_tallo_base = zona_pantalla_y2 - 8
        tallo_pts = [
            (x_tallo + (px - min_tx) * escala_pantalla,
             y_tallo_base - (py - y_base_geo) * escala_pantalla)
            for px, py in tallo
        ]
        ancho_tallo_dib = ancho_tallo * escala_pantalla
        alto_tallo_dib = altura_pantalla * escala_pantalla
        canvas.create_line(x_tallo - 18, y_tallo_base, x_tallo + ancho_tallo_dib + 120, y_tallo_base,
                           fill="#D7DBDD", width=1)
        canvas.create_polygon(tallo_pts, fill="#D5DBDB", outline="#2C3E50", width=2)

        if diagramas.get("pantalla"):
            x_diag_pantalla = x_tallo + ancho_tallo_dib + 20
            max_ancho_pantalla = max(28, min(84, zona_x2 - x_diag_pantalla - 12))
            self._dibujar_diagrama_vertical_resumen(
                canvas,
                x_diag_pantalla,
                y_tallo_base,
                alto_tallo_dib,
                diagramas["pantalla"]["x"],
                diagramas["pantalla"][serie_key],
                max_ancho_pantalla,
                color,
                "Pantalla",
                hacia_derecha=True
            )

        base = perfil["base"]
        eb = max(refs["y_base_superior"], 0.10)
        escala_base = min((zona_w - 32) / max(ancho_total, 0.10),
                          (zona_zapata_y2 - zona_zapata_y1 - 58) / max(eb, 0.10))
        escala_base = max(1.0, escala_base)
        ancho_base_dib = ancho_total * escala_base
        x_base = zona_x1 + max(0, (zona_w - ancho_base_dib) / 2.0)
        y_base = zona_zapata_y2 - 40
        base_pts = [(x_base + px * escala_base, y_base - py * escala_base) for px, py in base]
        canvas.create_line(x_base - 22, y_base, x_base + ancho_base_dib + 24, y_base,
                           fill="#A67C52", width=2)
        canvas.create_polygon(base_pts, fill="#BDC3C7", outline="#2C3E50", width=2)
        y_base_superior = y_base - refs["y_base_superior"] * escala_base

        if diagramas.get("talon"):
            self._dibujar_diagrama_horizontal_resumen(
                canvas,
                x_base + refs["x_talon_inicio"] * escala_base,
                y_base_superior - 12,
                (refs["x_talon_fin"] - refs["x_talon_inicio"]) * escala_base,
                diagramas["talon"]["x"],
                diagramas["talon"][serie_key],
                min(48, (zona_zapata_y2 - zona_zapata_y1) * 0.22),
                color,
                "Talon",
                invertido=False,
                hacia_abajo=False
            )

        if diagramas.get("punta"):
            self._dibujar_diagrama_horizontal_resumen(
                canvas,
                x_base + refs["x_punta_fin"] * escala_base,
                y_base + 8,
                refs["x_punta_fin"] * escala_base,
                diagramas["punta"]["x"],
                diagramas["punta"][serie_key],
                min(44, (zona_zapata_y2 - zona_zapata_y1) * 0.20),
                color,
                "Punta",
                invertido=True,
                hacia_abajo=True
            )

        if modo == "momento":
            items = [
                ("Pantalla", f"{datos.get('mu_p', 0.0):.3f} kN*m"),
                ("Talon", f"{datos.get('mu_talon', 0.0):.3f} kN*m"),
                ("Punta", f"{datos.get('mu_punta', 0.0):.3f} kN*m")
            ]
        else:
            items = [
                ("Pantalla", f"{datos.get('vu_p', 0.0):.3f} kN"),
                ("Talon", f"{datos.get('vu_talon', 0.0):.3f} kN"),
                ("Punta", f"{datos.get('vu_punta', 0.0):.3f} kN")
            ]

        lx = x + (w * 0.735)
        ly = y + 72
        for i, (nombre, valor) in enumerate(items):
            by = ly + (i * 78)
            canvas.create_rectangle(lx, by, x2 - 12, by + 58, fill="#FFFFFF", outline="#E5E7E9", width=1)
            canvas.create_rectangle(lx + 12, by + 13, lx + 21, by + 22, fill=color, outline=color)
            canvas.create_text(lx + 32, by + 17, text=nombre, anchor="w",
                               font=("Arial", 10, "bold"), fill="#2C3E50")
            canvas.create_text(lx + 32, by + 39, text=valor, anchor="w",
                               font=("Arial", 10), fill=color)

    def _dibujar_diagrama_vertical_resumen(self, canvas, x_base, y_base, alto, ejes_y, valores, max_ancho, color,
                                           etiqueta, hacia_derecha=False):
        if not ejes_y or not valores or alto <= 0:
            return

        max_y = max(ejes_y) if max(ejes_y) > 0 else 1.0
        max_v = max(abs(v) for v in valores) if any(abs(v) > 0 for v in valores) else 1.0

        canvas.create_line(x_base, y_base, x_base, y_base - alto, fill="#AEB6BF", width=1)

        puntos = []
        signos = set()
        for pos_y, val in zip(ejes_y, valores):
            y = y_base - (pos_y / max_y) * alto
            if hacia_derecha:
                x = x_base + (abs(val) / max_v) * max_ancho if val >= 0 else x_base - (abs(val) / max_v) * max_ancho
            else:
                x = x_base - (abs(val) / max_v) * max_ancho if val >= 0 else x_base + (abs(val) / max_v) * max_ancho
            puntos.extend([x, y])
            if abs(val) > 1e-9:
                signos.add(1 if val >= 0 else -1)

        if len(signos) <= 1 and len(puntos) >= 4:
            canvas.create_polygon(
                [x_base, y_base] + puntos + [x_base, y_base - alto],
                fill=color,
                outline="",
                stipple="gray50"
            )
        if len(puntos) >= 4:
            canvas.create_line(*puntos, fill=color, width=2.2, smooth=True)

        x_etiqueta = x_base + 4 if hacia_derecha else x_base - max_ancho
        canvas.create_text(x_etiqueta, y_base - alto + 12, text=etiqueta, anchor="w",
                           font=("Arial", 8, "bold"), fill="#2C3E50")

    def _dibujar_diagrama_horizontal_resumen(self, canvas, x_inicio, y_base, largo, ejes_x, valores, max_alto, color,
                                             etiqueta, invertido=False, hacia_abajo=False):
        if not ejes_x or not valores or largo <= 0:
            return

        max_x = max(ejes_x) if max(ejes_x) > 0 else 1.0
        max_v = max(abs(v) for v in valores) if any(abs(v) > 0 for v in valores) else 1.0

        if invertido:
            canvas.create_line(x_inicio, y_base, x_inicio - largo, y_base, fill="#AEB6BF", width=1)
        else:
            canvas.create_line(x_inicio, y_base, x_inicio + largo, y_base, fill="#AEB6BF", width=1)

        puntos = []
        signos = set()
        for pos_x, val in zip(ejes_x, valores):
            x = x_inicio - (pos_x / max_x) * largo if invertido else x_inicio + (pos_x / max_x) * largo
            if hacia_abajo:
                y = y_base + (abs(val) / max_v) * max_alto
            else:
                y = y_base - (val / max_v) * max_alto
            puntos.extend([x, y])
            if abs(val) > 1e-9:
                signos.add(1 if val >= 0 else -1)

        if len(signos) <= 1 and len(puntos) >= 4:
            x_fin = x_inicio - largo if invertido else x_inicio + largo
            canvas.create_polygon(
                [x_inicio, y_base] + puntos + [x_fin, y_base],
                fill=color,
                outline="",
                stipple="gray50"
            )
        if len(puntos) >= 4:
            canvas.create_line(*puntos, fill=color, width=2.2, smooth=True)

        x_texto = x_inicio - largo + 4 if invertido else x_inicio + 4
        y_texto = y_base + max_alto + 14 if hacia_abajo else y_base - max_alto - 12
        canvas.create_text(x_texto, y_texto, text=etiqueta, anchor="w",
                           font=("Arial", 8, "bold"), fill="#2C3E50")

    def _obtener_diagramas_resumen_diseno(self):
        diagramas = {}

        pantalla = self._calcular_diagrama_pantalla_resumen()
        if pantalla:
            diagramas["pantalla"] = pantalla

        talon = self._calcular_diagrama_talon_resumen()
        if talon:
            diagramas["talon"] = talon

        punta = self._calcular_diagrama_punta_resumen()
        if punta:
            diagramas["punta"] = punta

        return diagramas

    def _calcular_diagrama_pantalla_resumen(self):
        try:
            import math

            H = float(self.datos_geo["H"])
            ka = float(self.datos_suelo["ka"])
            gamma_E = float(self.datos_suelo["rho_e"])
            gamma_M = float(self.datos_suelo["rho_muro"])
            heq = self._actualizar_heq_automatico()
            bt = float(self.datos_geo["bt"])
            ec = float(self.datos_geo["ec"])
            b_pan = float(self.datos_geo["b1"])
            z_val = float(self.datos_suelo["z"])
            fa_val = float(self.datos_suelo["Fa"])
            kh = 0.6 * z_val * fa_val
            rf_base = getattr(self, 'res_fuerzas', {})
            F_PAE = float(rf_base.get("FPAE", 0.0))

            h = H
            qLL = ka * gamma_E * heq * 1.0
            qEH = gamma_E * h * ka * 1.0
            qPAE = (2.0 * F_PAE) / h if h > 0 else 0.0

            F_PIR_EH = gamma_E * h * bt * kh * 1.0
            qPIR_EH = (2.0 * F_PIR_EH) / h if h > 0 else 0.0
            F_PIR_DC1 = (ec * h) * gamma_M * kh * 1.0
            qPIR1 = (2.0 * F_PIR_DC1) / h if h > 0 else 0.0
            F_PIR_DC2 = ((h ** 2 * b_pan) / (2.0 * h)) * gamma_M * kh * 1.0
            qPIR2 = (2.0 * F_PIR_DC2) / h if h > 0 else 0.0

            R_LL = qLL * h
            M_LL = qLL * h * (h / 2.0)
            R_EH = gamma_E * h * ka * 1.0 * (h / 2.0)
            M_EH = R_EH * (h / 3.0)
            R_PAE = F_PAE
            M_PAE = R_PAE * (2.0 * h / 3.0)
            R_PIR = F_PIR_EH + F_PIR_DC1 + F_PIR_DC2
            M_PIR = F_PIR_EH * (h / 3.0) + F_PIR_DC1 * (h / 3.0) + F_PIR_DC2 * (h / 3.0)

            vh_pp = []
            vv_ll_vals = []
            mm_ll_vals = []
            vv_eh_vals = []
            mm_eh_vals = []
            vv_pae_vals = []
            mm_pae_vals = []
            vv_pir_vals = []
            mm_pir_vals = []
            steps = int(round(h / 0.1))

            for i in range(steps + 1):
                x = i * 0.1
                if i == steps:
                    x = h

                vh_pp.append(x)

                vv_ll_i = R_LL - qLL * x
                mm_ll_i = M_LL - qLL * x * (h - (x / 2.0))

                v1_eh = x * (qEH - (qEH * x) / h) + (x * qEH * x) / (2.0 * h) if h > 0 else 0.0
                vv_eh_i = R_EH - v1_eh
                m1_eh = (x ** 2 / 2.0) * (qEH - (qEH * x) / h) + (x * qEH * x ** 2) / (6.0 * h) if h > 0 else 0.0
                mm_eh_i = M_EH - m1_eh

                v1_pae = ((qPAE / h) * x) * (x / 2.0) if h > 0 else 0.0
                vv_pae_i = R_PAE - v1_pae
                m1_pae = ((qPAE * h) / 2.0) * x - (qPAE / (6.0 * h)) * x ** 3 - ((qPAE * h ** 2) / 3.0) if h > 0 else 0.0
                mm_pae_i = -m1_pae

                v1_pir = (qPIR_EH * x ** 2) / (2.0 * h) + (qPIR_EH - (qPIR_EH * x) / h) * x if h > 0 else 0.0
                v2_pir = (qPIR1 * x ** 2) / (2.0 * h) + (qPIR1 - (qPIR1 * x) / h) * x if h > 0 else 0.0
                v3_pir = (qPIR2 * x ** 2) / (2.0 * h) + (qPIR2 - (qPIR2 * x) / h) * x if h > 0 else 0.0
                vv_pir_i = R_PIR - v1_pir - v2_pir - v3_pir

                m1_pir = (qPIR_EH * x ** 3) / (6.0 * h) + (qPIR_EH - (qPIR_EH * x) / h) * (x ** 2 / 2.0) if h > 0 else 0.0
                m2_pir = (qPIR1 * x ** 3) / (6.0 * h) + (qPIR1 - (qPIR1 * x) / h) * (x ** 2 / 2.0) if h > 0 else 0.0
                m3_pir = (qPIR2 * x ** 3) / (6.0 * h) + (qPIR2 - (qPIR2 * x) / h) * (x ** 2 / 2.0) if h > 0 else 0.0
                mm_pir_i = M_PIR - m1_pir - m2_pir - m3_pir

                vv_ll_vals.append(vv_ll_i)
                mm_ll_vals.append(mm_ll_i)
                vv_eh_vals.append(vv_eh_i)
                mm_eh_vals.append(mm_eh_i)
                vv_pae_vals.append(vv_pae_i)
                mm_pae_vals.append(mm_pae_i)
                vv_pir_vals.append(vv_pir_i)
                mm_pir_vals.append(mm_pir_i)

            factores_s1 = [(1.0, 1.0), (1.75, 1.50), (1.75, 1.50), (1.75, 1.50), (1.75, 1.00), (1.75, 1.50), (1.75, 1.00), (1.75, 1.50)]
            nombres_s1 = ["Servicio", "Strength 1", "Strength 2", "Strength 3", "Strength 4", "Strength 5", "Strength 6", "Strength 7"]
            factores_ex = [(0.0, 1.0, 0.5, 1.0), (0.0, 1.0, 1.0, 0.5), (1.0, 1.0, 0.5, 1.0), (1.0, 1.0, 1.0, 0.5), (1.0, 1.0, 0.5, 1.0), (1.0, 1.0, 1.0, 0.5)]
            nombres_ex = ["Extreme Event 1", "Extreme Event 2", "Extreme Event 3", "Extreme Event 4", "Extreme Event 5", "Extreme Event 6"]

            v_s1 = [R_LL * f_ll + R_EH * f_eh for f_ll, f_eh in factores_s1]
            m_s1 = [M_LL * f_ll + M_EH * f_eh for f_ll, f_eh in factores_s1]
            v_ex = [R_LL * f_ll + R_EH * f_eh + R_PAE * f_pae + R_PIR * f_pir for f_ll, f_eh, f_pae, f_pir in factores_ex]
            m_ex = [M_LL * f_ll + M_EH * f_eh + M_PAE * f_pae + M_PIR * f_pir for f_ll, f_eh, f_pae, f_pir in factores_ex]

            if max(v_s1) >= max(v_ex):
                idx_v = v_s1.index(max(v_s1))
                f_ll, f_eh = factores_s1[idx_v]
                v_diseno = [ll * f_ll + eh * f_eh for ll, eh in zip(vv_ll_vals, vv_eh_vals)]
                caso_v = nombres_s1[idx_v]
            else:
                idx_v = v_ex.index(max(v_ex))
                f_ll, f_eh, f_pae, f_pir = factores_ex[idx_v]
                v_diseno = [ll * f_ll + eh * f_eh + pae * f_pae + pir * f_pir for ll, eh, pae, pir in zip(vv_ll_vals, vv_eh_vals, vv_pae_vals, vv_pir_vals)]
                caso_v = nombres_ex[idx_v]

            if max(m_s1) >= max(m_ex):
                idx_m = m_s1.index(max(m_s1))
                f_ll, f_eh = factores_s1[idx_m]
                m_diseno = [ll * f_ll + eh * f_eh for ll, eh in zip(mm_ll_vals, mm_eh_vals)]
                caso_m = nombres_s1[idx_m]
            else:
                idx_m = m_ex.index(max(m_ex))
                f_ll, f_eh, f_pae, f_pir = factores_ex[idx_m]
                m_diseno = [ll * f_ll + eh * f_eh + pae * f_pae + pir * f_pir for ll, eh, pae, pir in zip(mm_ll_vals, mm_eh_vals, mm_pae_vals, mm_pir_vals)]
                caso_m = nombres_ex[idx_m]

            return {"x": vh_pp, "v": v_diseno, "m": m_diseno, "caso_v": caso_v, "caso_m": caso_m}
        except Exception:
            return None

    def _calcular_diagrama_talon_resumen(self):
        try:
            import math

            B = float(self.datos_geo["B"])
            bt = float(self.datos_geo["bt"])
            H = float(self.datos_geo["H"])
            hc = float(self.datos_geo["eb"])
            alpha_deg = float(self.datos_geo["alpha"])
            gamma_E = float(self.datos_suelo["rho_e"])
            heq = self._actualizar_heq_automatico()
            rf = getattr(self, 'res_fuerzas', {})

            M_EH = float(rf.get("MEH", 0.0))
            M_LLH = float(rf.get("MLLH", 0.0))
            M_PAE = float(rf.get("MPAE", 0.0))
            M_PIR = float(rf.get("MPIR", 0.0))
            M_DC = float(rf.get("MDC", 0.0))
            M_EV = float(rf.get("MEV", 0.0))
            M_Pp = float(rf.get("MPp", 0.0))
            M_LLV = float(rf.get("MLLV", 0.0))
            F_DC = float(rf.get("FDC", 0.0))
            F_EV = float(rf.get("FEV", 0.0))
            F_LLV = float(rf.get("FLLV", 0.0))

            M_UD = M_EH + M_LLH + M_PAE + M_PIR
            M_RD = M_DC + M_EV + M_Pp + M_LLV
            FV_D = F_DC + F_EV + F_LLV
            e_D = (B / 2.0) - ((M_RD - M_UD) / FV_D) if FV_D > 0 else 0.0

            sigma_max_D = (FV_D / B) * (1.0 + 6.0 * e_D / B) if B > 0 else 0.0
            sigma_min_D = (FV_D / B) * (1.0 - 6.0 * e_D / B) if B > 0 else 0.0

            combos_str1 = [
                (1.00, 1.00, 1.00, 1.00, 1.00, 0.0, 0.0), (0.90, 1.50, 1.00, 1.75, 1.75, 0.0, 0.0),
                (1.25, 1.50, 1.00, 1.75, 1.75, 0.0, 0.0), (0.90, 1.50, 1.35, 1.75, 1.75, 0.0, 0.0),
                (0.90, 1.00, 1.35, 1.75, 1.75, 0.0, 0.0), (1.25, 1.50, 1.35, 1.75, 1.75, 0.0, 0.0),
                (1.25, 1.00, 1.35, 0.00, 1.75, 0.0, 0.0), (1.25, 1.50, 1.00, 0.00, 1.75, 0.0, 0.0)
            ]
            combos_ext = [
                (1.00, 1.00, 1.00, 0.00, 0.00, 0.50, 1.00), (1.00, 1.00, 1.00, 0.00, 0.00, 1.00, 0.50),
                (1.00, 1.00, 1.00, 0.00, 1.00, 0.50, 1.00), (1.00, 1.00, 1.00, 0.00, 1.00, 1.00, 0.50),
                (1.00, 1.00, 1.00, 1.00, 1.00, 0.50, 1.00), (1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.50)
            ]

            def calcular_presiones(combos):
                s_max_arr, s_min_arr = [], []
                for dc, eh, ev, llv, llh, eqpae, eqpir in combos:
                    mud = M_EH * eh + M_LLH * llh + M_PAE * eqpae + M_PIR * eqpir
                    mrd = M_DC * dc + M_EV * ev + M_Pp * eh + M_LLV * llv
                    fvd = F_DC * dc + F_EV * ev + F_LLV * llv
                    e_val = (B / 2.0) - ((mrd - mud) / fvd) if fvd > 0 else 0
                    s_max = (fvd / B) * (1.0 + 6.0 * e_val / B) if B > 0 else 0
                    s_min = (fvd / B) * (1.0 - 6.0 * e_val / B) if B > 0 else 0
                    s_max_arr.append(s_max)
                    s_min_arr.append(s_min)
                return s_max_arr, s_min_arr

            s_max_str, s_min_str = calcular_presiones(combos_str1)
            s_max_ext, s_min_ext = calcular_presiones(combos_ext)
            max_str = max(s_max_str) if s_max_str else 0.0
            max_ext = max(s_max_ext) if s_max_ext else 0.0
            rige_estatica = max_str > max_ext

            if rige_estatica:
                k = s_max_str.index(max_str) if max_str in s_max_str else 0
                FMoR = max_str
                FTiRD = s_min_str[k] if len(s_min_str) > k else 0.0
            else:
                k = s_max_ext.index(max_ext) if max_ext in s_max_ext else 0
                FMoR = max_ext
                FTiRD = s_min_ext[k] if len(s_min_ext) > k else 0.0

            FToRD = ((FMoR - FTiRD) / B) * bt + FTiRD if B > 0 else 0.0
            H_prime = H + hc + (bt * math.sin(math.radians(alpha_deg)))

            F_LLo_T = gamma_E * heq * 1.0
            F_EHo_T = gamma_E * H * 1.0
            F_LLi_T = gamma_E * heq * 1.0
            F_EHi_T = gamma_E * H_prime * 1.0

            S_I_ll = [c[4] for c in combos_str1[1:]]
            S_I_eh = [c[1] for c in combos_str1[1:]]
            EX_I_ll = [c[4] for c in combos_ext]
            EX_I_eh = [c[1] for c in combos_ext]

            F_To_serv = F_LLo_T * 1.0 + F_EHo_T * 1.0
            F_To_str_vals = [F_To_serv] + [F_LLo_T * ll + F_EHo_T * eh for ll, eh in zip(S_I_ll, S_I_eh)]
            F_To_ext_vals = [F_LLo_T * ll + F_EHo_T * eh for ll, eh in zip(EX_I_ll, EX_I_eh)]
            F_Ti_serv = F_LLi_T * 1.0 + F_EHi_T * 1.0
            F_Ti_str_vals = [F_Ti_serv] + [F_LLi_T * ll + F_EHi_T * eh for ll, eh in zip(S_I_ll, S_I_eh)]
            F_Ti_ext_vals = [F_LLi_T * ll + F_EHi_T * eh for ll, eh in zip(EX_I_ll, EX_I_eh)]

            if rige_estatica:
                FToD = F_To_str_vals[k] if len(F_To_str_vals) > k else 0.0
                FTiD = F_Ti_str_vals[k] if len(F_Ti_str_vals) > k else 0.0
            else:
                FToD = F_To_ext_vals[k] if len(F_To_ext_vals) > k else 0.0
                FTiD = F_Ti_ext_vals[k] if len(F_Ti_ext_vals) > k else 0.0

            F_FRTo = FTiD - FTiRD
            F_FRTi = FToD - FToRD

            def calc_esfuerzos_talon(x_val):
                if F_FRTi > 0:
                    V1 = F_FRTi * bt - F_FRTi * x_val
                    V2 = (F_FRTo - F_FRTi) * (bt / 2.0) - ((F_FRTo - F_FRTi) / (2.0 * bt)) * (x_val ** 2) if bt > 0 else 0
                    v_x = V1 + V2
                    M1 = -F_FRTi * (bt ** 2) / 2.0 + F_FRTi * bt * x_val - F_FRTi * (x_val ** 2) / 2.0
                    M2_1 = (F_FRTo - F_FRTi) * bt * x_val / 2.0
                    M2_2 = (F_FRTo - F_FRTi) * (x_val ** 3) / (6.0 * bt) if bt > 0 else 0
                    M2_3 = (F_FRTo - F_FRTi) * (bt ** 2) / 3.0
                    m_x = M1 + M2_1 - M2_2 - M2_3
                else:
                    V1_1 = F_FRTi * (bt - x_val)
                    V1_2 = (F_FRTo - F_FRTi) * (bt ** 2 - x_val ** 2) / (2.0 * bt) if bt > 0 else 0
                    v_x = V1_1 + V1_2
                    M1_1 = F_FRTi * ((bt - x_val) ** 2) / 2.0
                    M1_2 = (F_FRTo - F_FRTi) * ((bt - x_val) ** 2) * (2.0 * bt + x_val) / (6.0 * bt) if bt > 0 else 0
                    m_x = -(M1_1 + M1_2)
                return v_x, m_x

            l_tal = []
            v_tal = []
            m_tal = []
            pasos_plot = int(math.ceil(bt / 0.1)) if bt > 0 else 0
            for i in range(pasos_plot + 1):
                x = i * 0.1
                if x > bt:
                    x = bt
                v_x, m_x = calc_esfuerzos_talon(x)
                l_tal.append(x)
                v_tal.append(abs(v_x))
                m_tal.append(abs(m_x))

            return {"x": l_tal, "v": v_tal, "m": m_tal}
        except Exception:
            return None

    def _calcular_diagrama_punta_resumen(self):
        try:
            import math

            B = float(self.datos_geo["B"])
            bt = float(self.datos_geo["bt"])
            bp = float(self.datos_geo["bp"])
            b_pan = float(self.datos_geo["b1"])
            b_pun = bp if bp > 0 else 0.001
            d_est = getattr(self, 'datos_estabilidad', {})
            FTiRD = float(d_est["FTiRD"])
            FMoR = float(d_est["FMoR"])
            FPoRD = ((FMoR - FTiRD) / B) * (bt + b_pan) + FTiRD if B > 0 else 0.0

            def calc_esfuerzos_punta(x_dist):
                v_x = FPoRD * (b_pun - x_dist) + (FMoR - FPoRD) * (b_pun ** 2 - x_dist ** 2) / (2.0 * b_pun) if b_pun > 0 else 0.0
                m_x = FPoRD * (b_pun * x_dist - (x_dist ** 2) / 2.0 - (b_pun ** 2) / 2.0) + \
                      (FMoR - FPoRD) * ((b_pun * x_dist) / 2.0 - (x_dist ** 3) / (6.0 * b_pun) - (b_pun ** 2) / 3.0) if b_pun > 0 else 0.0
                return v_x, m_x

            l_pun = []
            v_pun = []
            m_pun = []
            pasos_plot = int(math.ceil(b_pun / 0.01))
            for i in range(pasos_plot + 1):
                x_dist = i * 0.01
                if x_dist > b_pun:
                    x_dist = b_pun
                if i == pasos_plot:
                    x_dist = b_pun
                v_x, m_x = calc_esfuerzos_punta(x_dist)
                l_pun.append(x_dist)
                v_pun.append(abs(v_x))
                m_pun.append(m_x)

            return {"x": l_pun, "v": v_pun, "m": m_pun}
        except Exception:
            return None

    def _obtener_perfil_muro_esquematico(self):
        try:
            H = float(self.datos_geo["H"])
            B = float(self.datos_geo["B"])
            eb = float(self.datos_geo["eb"])
            bp = float(self.datos_geo["bp"])
            b1 = float(self.datos_geo["b1"])
            ec = float(self.datos_geo["ec"])
            be = float(self.datos_geo["be"])

            base = [(0, 0), (B, 0), (B, eb), (0, eb)]

            if self.tipo_muro_actual == "Gravedad":
                x_back_bottom = bp + b1 + ec + be
                x_back_top = bp + b1 + ec
                tallo = [(bp, eb), (x_back_bottom, eb), (x_back_top, eb + H), (bp + b1, eb + H)]
                x_talon_inicio = x_back_bottom
            else:
                x_back = bp + b1 + ec
                tallo = [(bp, eb), (x_back, eb), (x_back, eb + H), (bp + b1, eb + H)]
                x_talon_inicio = x_back

            referencias = {
                "x_pantalla_frente": bp + b1,
                "x_talon_inicio": x_talon_inicio,
                "x_talon_fin": B,
                "x_punta_fin": bp,
                "y_base_superior": eb,
                "altura_pantalla": H
            }
            return {"base": base, "tallo": tallo, "referencias": referencias}, B, H + eb
        except Exception:
            return None, 0, 0
# ==========================================
    # 14. DETERMINACIÓN DE ESFUERZOS - PUNTA
    # ==========================================
    def ir_a_diseno_zapata_punta(self):
        self._volver_pestana_anterior = self.ir_a_diseno_zapata_punta
        self.limpiar_contenedor()

        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE MOMENTOS Y CORTANTES", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="DETERMINACIÓN DE MOMENTOS Y CORTANTES DE DISEÑO (PUNTA)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A TALÓN", command=self.ir_a_diseno_zapata_talon, bg="#7f8c8d", fg="white",
                  font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior),
                  bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10,
                  pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white",
                  font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="SIGUIENTE: INGRESO DE PARÁMETROS PARA ARMADOS >", command=self.ir_a_armados,
                  bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10,
                  pady=5).pack(side="left", padx=5)
        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        cuerpo = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        cuerpo.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((self.contenedor.winfo_width() // 2 if self.contenedor.winfo_width() > 1 else 600, 0), window=cuerpo, anchor="n")

        def on_canvas_resize(e): canvas_scroll.coords(canvas_window, (e.width // 2, 0))
        canvas_scroll.bind("<Configure>", on_canvas_resize)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_punta(event):
            try: canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except: pass
        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_punta)

        f_combobox = tk.Frame(cuerpo, bg=COLOR_FONDO)
        f_combobox.pack(pady=10, fill="x")

        f_combo_centrar = tk.Frame(f_combobox, bg=COLOR_FONDO)
        f_combo_centrar.pack(expand=True)

        from tkinter import ttk
        tk.Label(f_combo_centrar, text=" |  Vista de Resultados:", bg=COLOR_FONDO, font=("Arial", 10, "bold"), fg=COLOR_TEXTO).pack(side="left", padx=(10, 5))

        opciones_vista = [
            "1. Diagramas de las fuerzas actuantes",
            "2. Determinación de momentos y cortantes de diseño (punta)"
        ]
        self.combo_vista_punta = ttk.Combobox(f_combo_centrar, values=opciones_vista, state="readonly", width=55)
        self.combo_vista_punta.current(0)
        self.combo_vista_punta.pack(side="left", padx=5)

        self.main_punta_content = tk.Frame(cuerpo, bg=COLOR_FONDO)
        self.main_punta_content.pack(fill="both", expand=True)

        self.combo_vista_punta.bind("<<ComboboxSelected>>", self.actualizar_vista_punta)
        self.actualizar_vista_punta()

    def actualizar_vista_punta(self, event=None):
        for widget in self.main_punta_content.winfo_children():
            widget.destroy()

        cnt_centrado = self.main_punta_content
        vista = self.combo_vista_punta.get()

        import math
        try:
            B = float(self.datos_geo["B"])
            bt = float(self.datos_geo["bt"])
            bp = float(self.datos_geo["bp"])
            b_pan = float(self.datos_geo["b1"])
            b_pun = bp

            d_est = getattr(self, 'datos_estabilidad', {})

            FTiRD = float(d_est["FTiRD"])
            FMoR = float(d_est["FMoR"])

            FPoRD = ((FMoR - FTiRD) / B) * (bt + b_pan) + FTiRD

            def calc_esfuerzos_punta(x_dist):
                v_x = FPoRD * (b_pun - x_dist) + (FMoR - FPoRD) * (b_pun**2 - x_dist**2) / (2.0 * b_pun)
                m_x = FPoRD * (b_pun * x_dist - (x_dist**2)/2.0 - (b_pun**2)/2.0) + \
                      (FMoR - FPoRD) * ((b_pun * x_dist)/2.0 - (x_dist**3)/(6.0 * b_pun) - (b_pun**2)/3.0)
                return v_x, m_x

            v_max_val, m_max_val = calc_esfuerzos_punta(0.0)
            V_Pun_D = abs(v_max_val)
            M_Pun_D = abs(m_max_val)

            if not hasattr(self, 'datos_esfuerzos'): self.datos_esfuerzos = {}
            self.datos_esfuerzos["vu_punta"] = f"{V_Pun_D:.3f}"
            self.datos_esfuerzos["mu_punta"] = f"{M_Pun_D:.3f}"

        except Exception as e:
            tk.Label(cnt_centrado, text=f"Faltan calcular las fuerzas estáticas y sísmicas en el Talón. ({e})", fg="red", font=("Arial", 11)).pack(pady=20)
            return


        if "1." in vista:
            tk.Label(cnt_centrado, text="FUERZAS ACTUANTES SOBRE LA PUNTA", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(10, 20))

            tk.Label(cnt_centrado, text="c. Punta", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(10, 5))

            tk.Label(cnt_centrado, text="c.1. Determinación de fuerzas actuantes sobre la punta", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 10))

            self.crear_tabla_fuerzas(cnt_centrado, [
                ("FTiRD", FTiRD, "kN/m", "Fuerza de reacción mínima producida en el extremo del talón"),
                ("FMoR", FMoR, "kN/m", "Fuerza de reacción producida al final de la punta"),
                ("FPoRD", FPoRD, "kN/m", "Fuerza de reacción producida al inicio de la punta")
            ])

            vLP = [0.0, 0.0, -b_pun, -b_pun]
            vFPun_R = [0.0, -FPoRD, -FMoR, 0.0]

            self.crear_diagrama_poligono_cerrado_azul(cnt_centrado, vLP, vFPun_R,
                                               "Diagrama de la distribución de fuerzas - Punta",
                                               "vLP (m)", "vFPunR (kN/m)")

        elif "2." in vista:
            tk.Label(cnt_centrado, text="DETERMINACIÓN DE MOMENTOS Y CORTANTES DE DISEÑO (PUNTA)", font=("Arial", 12, "bold", "italic"), bg=COLOR_FONDO, fg="#2980B9").pack(pady=(10, 20))

            tk.Label(cnt_centrado, text="a. Tabla de momentos y cortantes", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(5, 5))

            f_resumen_esf = tk.Frame(cnt_centrado, bg="#BDC3C7", bd=1, relief="solid")
            f_resumen_esf.pack(fill="x", padx=100, pady=5)
            f_t_esf = tk.Frame(f_resumen_esf, bg="#FFFFFF"); f_t_esf.pack(fill="x")

            tk.Label(f_t_esf, text="Distancia LPun [m]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=8, width=20).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_esf, text="Cortante VPun [kN]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=25).grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_esf, text="Momento MPun [kN*m]", font=("Arial", 10, "bold"), bg="#EBEDEF", fg="#2C3E50", width=25).grid(row=0, column=2, sticky="nsew", padx=1, pady=1)
            f_t_esf.grid_columnconfigure(0, weight=1); f_t_esf.grid_columnconfigure(1, weight=1); f_t_esf.grid_columnconfigure(2, weight=1)

            x_vals_tab = [i * 0.2 for i in range(int(math.floor(b_pun / 0.2)) + 1)]
            if not any(abs(x - b_pun) < 0.001 for x in x_vals_tab):
                x_vals_tab.append(b_pun)

            L_Pun_tab = [-x for x in x_vals_tab]
            L_Pun_tab.sort() 

            for i, l_val in enumerate(L_Pun_tab):
                x_dist = abs(l_val)
                v_x, m_x = calc_esfuerzos_punta(x_dist)

                bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"

                es_diseno = abs(l_val) < 0.001
                fg_row = "#C0392B" if es_diseno else "#2C3E50"
                font_row = ("Arial", 10, "bold") if es_diseno else ("Arial", 10)

                tk.Label(f_t_esf, text=f"{abs(l_val):.2f}", font=font_row, bg=bg_row, fg=fg_row, pady=6).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)
                tk.Label(f_t_esf, text=f"{abs(v_x):.3f}", font=font_row, bg=bg_row, fg=fg_row).grid(row=i+1, column=1, sticky="nsew", padx=1, pady=1)
                tk.Label(f_t_esf, text=f"{abs(m_x):.3f}", font=font_row, bg=bg_row, fg=fg_row).grid(row=i+1, column=2, sticky="nsew", padx=1, pady=1)

            tk.Frame(cnt_centrado, height=10, bg=COLOR_FONDO).pack()

            tk.Label(cnt_centrado, text="b. Valores de diseño finales", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(15, 5))

            f_resumen_dis = tk.Frame(cnt_centrado, bg="#BDC3C7", bd=1, relief="solid")
            f_resumen_dis.pack(pady=5, padx=120, fill="x")
            f_t_dis = tk.Frame(f_resumen_dis, bg="#FFFFFF"); f_t_dis.pack(fill="x")

            tk.Label(f_t_dis, text="Cortante de Diseño (Vu) [kN]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B", pady=10).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_dis, text="Momento de Diseño (Mu) [kN*m]", font=("Arial", 11, "bold"), bg="#EBEDEF", fg="#C0392B").grid(row=0, column=1, sticky="nsew", padx=1, pady=1)
            f_t_dis.grid_columnconfigure(0, weight=1); f_t_dis.grid_columnconfigure(1, weight=1)

            tk.Label(f_t_dis, text=f"{V_Pun_D:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50", pady=10).grid(row=1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t_dis, text=f"{M_Pun_D:.3f}", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="#2C3E50").grid(row=1, column=1, sticky="nsew", padx=1, pady=1)

            tk.Label(cnt_centrado, text="c. Diagramas de momento y cortante", font=("Arial", 11, "bold", "italic"), bg=COLOR_FONDO, fg="#34495E").pack(pady=(20, 10))

            L_Pun_plot = []
            V_Pun_plot = []
            M_Pun_plot = []

            pasos_plot = int(math.ceil(b_pun / 0.01))
            for i in range(pasos_plot + 1):
                x_dist = i * 0.01
                if x_dist > b_pun: x_dist = b_pun
                if i == pasos_plot: x_dist = b_pun

                v_x, m_x = calc_esfuerzos_punta(x_dist)

                L_Pun_plot.append(-x_dist) 
                V_Pun_plot.append(abs(v_x)) 
                M_Pun_plot.append(m_x)      

            self.crear_diagramas_stem_punta(cnt_centrado, b_pun, L_Pun_plot, V_Pun_plot, M_Pun_plot)
    def crear_tabla_fuerzas(self, parent, datos):
        f_borde = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
        f_borde.pack(fill="x", padx=60, pady=5)
        f_t = tk.Frame(f_borde, bg="#FFFFFF"); f_t.pack(fill="x")

        f_t.grid_columnconfigure(0, weight=1); f_t.grid_columnconfigure(1, weight=1); f_t.grid_columnconfigure(2, weight=1); f_t.grid_columnconfigure(3, weight=2)

        for i, (p, v, u, d) in enumerate(datos):
            bg_row = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
            tk.Label(f_t, text=p, font=("Arial", 10, "bold"), bg=bg_row, fg="#34495E", pady=6).grid(row=i, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=f"{v:.3f}", font=("Arial", 10, "bold"), bg=bg_row, fg="#2C3E50").grid(row=i, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=u, font=("Arial", 10, "bold", "italic"), bg=bg_row, fg="#2980B9").grid(row=i, column=2, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=d, font=("Arial", 10, "italic"), bg=bg_row, fg="#5D6D7E", anchor="w", padx=10).grid(row=i, column=3, sticky="nsew", padx=1, pady=1)

    def crear_diagramas_stem_punta(self, parent, b_pun, L_Pun, V_Pun, M_Pun):
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            f_graf = tk.Frame(parent, bg=COLOR_FONDO)
            f_graf.pack(pady=10, fill="x")

            fig, axs = plt.subplots(2, 1, figsize=(10, 8), dpi=85)
            fig.patch.set_facecolor(COLOR_FONDO)
            fig.subplots_adjust(bottom=0.10, left=0.10, right=0.95, top=0.95, hspace=0.4)

            axs[0].set_facecolor('#FFFFFF')
            markerline, stemlines, baseline = axs[0].stem(L_Pun, V_Pun, linefmt='-', basefmt='k-')
            plt.setp(markerline, markerfacecolor='white', markeredgecolor='darkblue', markersize=4)
            plt.setp(stemlines, color='darkblue', linewidth=1.5)

            axs[0].set_title("Diagrama de fuerza cortante de diseño - Punta", fontsize=11, color='#34495E', fontstyle='italic', pad=10)
            axs[0].set_xlabel("LPun (m)", fontsize=9, fontweight='bold', color='darkblue', fontstyle='italic')
            axs[0].set_ylabel("VPun (kN)", fontsize=9, fontweight='bold', color='darkblue', fontstyle='italic')

            axs[0].grid(True, linestyle='-', linewidth=0.5, color='#E5E7E9')
            axs[0].spines['top'].set_visible(False); axs[0].spines['right'].set_visible(False)
            axs[0].spines['bottom'].set_position('zero')

            axs[0].set_xlim(-b_pun - 0.1, 0.1)

            axs[1].set_facecolor('#FFFFFF')
            markerline2, stemlines2, baseline2 = axs[1].stem(L_Pun, M_Pun, linefmt='-', basefmt='k-')
            plt.setp(markerline2, markerfacecolor='white', markeredgecolor='#C0392B', markersize=4)
            plt.setp(stemlines2, color='#C0392B', linewidth=1.5)

            axs[1].set_title("Diagrama de fuerza momento de diseño - Punta", fontsize=11, color='#34495E', fontstyle='italic', pad=10)
            axs[1].set_xlabel("LPun (m)", fontsize=9, fontweight='bold', color='#C0392B', fontstyle='italic')
            axs[1].set_ylabel("MPun (kN*m)", fontsize=9, fontweight='bold', color='#C0392B', fontstyle='italic')

            axs[1].grid(True, linestyle='-', linewidth=0.5, color='#E5E7E9')
            axs[1].spines['top'].set_visible(False); axs[1].spines['right'].set_visible(False)
            axs[1].spines['bottom'].set_position('zero')

            axs[1].set_xlim(-b_pun - 0.1, 0.1)

            canvas3 = FigureCanvasTkAgg(fig, master=f_graf)
            canvas3.draw()
            canvas3.get_tk_widget().pack()
        except Exception: pass
# ==========================================
    # 13. PESTAÑA DE DISEÑO DE ARMADOS (DATOS GENERALES)
    # ==========================================
    def ir_a_armados(self):
        self._volver_pestana_anterior = self.ir_a_armados
        self.limpiar_contenedor()

        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE ARMADOS ESTRUCTURALES", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="INGRESO DE PARÁMETROS DE DISEÑO", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg="white").pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A PUNTA", command=self.ir_a_diseno_zapata_punta, bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior), bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="SIGUIENTE: ARMADOS ESTRUCTURALES >", command=self.guardar_y_ir_calculo_armados, bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        cuerpo = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        cuerpo.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((self.contenedor.winfo_width()//2, 0), window=cuerpo, anchor="n")

        def on_canvas_resize(e):
            canvas_scroll.coords(canvas_window, (e.width // 2, 0))

        canvas_scroll.bind("<Configure>", on_canvas_resize)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_armados(event):
            canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_armados)

        panel_central = tk.Frame(cuerpo, bg=COLOR_PANEL, relief="groove", bd=1)
        panel_central.pack(pady=30)

        try:
            esf = getattr(self, 'datos_esfuerzos', {})
            vu_p = float(esf.get("vu_p", 0.0))
            mu_p = float(esf.get("mu_p", 0.0))
            ms_p = float(esf.get("ms_p", 0.0))
            vu_talon = float(esf.get("vu_talon", 0.0))
            mu_talon = float(esf.get("mu_talon", 0.0))
            vu_punta = float(esf.get("vu_punta", 0.0))
            mu_punta = float(esf.get("mu_punta", 0.0))
        except:
            vu_p, mu_p, ms_p, vu_talon, mu_talon, vu_punta, mu_punta = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0

        tk.Label(panel_central, text="Resumen de Esfuerzos Últimos de Diseño", font=("Arial", 11, "bold", "italic"), bg=COLOR_PANEL, fg="#34495E").pack(pady=(20, 5))

        f_resumen_esf = tk.Frame(panel_central, bg="#BDC3C7", bd=1, relief="solid")
        f_resumen_esf.pack(pady=(0, 20), padx=30, fill="x")

        f_t = tk.Frame(f_resumen_esf, bg="#FFFFFF")
        f_t.pack(fill="x")

        cabeceras = ["Elemento Estructural", "Cortante de Diseño (Vu)", "Unidad", "Momento de Diseño (Mu)", "Unidad", "Momento de Servicio (Ms P)", "Unidad"]

        for j, h in enumerate(cabeceras):
            tk.Label(f_t, text=h, font=("Arial", 9, "bold"), bg="#EBEDEF", fg="#2C3E50", pady=8).grid(row=0, column=j, sticky="nsew", padx=1, pady=1)
            f_t.grid_columnconfigure(j, weight=1)
        for j, ancho_col in enumerate([190, 145, 70, 160, 75, 170, 75]):
            f_t.grid_columnconfigure(j, minsize=ancho_col)

        elementos = [
            ("Pantalla", vu_p, "kN", mu_p, "kN*m", ms_p, "kN*m"),
            ("Talón", vu_talon, "kN", mu_talon, "kN*m", None, "-"),
            ("Punta", vu_punta, "kN", mu_punta, "kN*m", None, "-")
        ]

        for i, (elem, vu, u_v, mu, u_m, ms, u_ms) in enumerate(elementos):
            bg_c = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
            tk.Label(f_t, text=elem, font=("Arial", 10, "bold"), bg=bg_c, fg="#34495E", pady=6).grid(row=i + 1, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=f"{vu:.3f}", font=("Arial", 10, "bold"), bg=bg_c, fg="#2C3E50", pady=6).grid(row=i + 1, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=u_v, font=("Arial", 10, "bold", "italic"), bg=bg_c, fg="#2980B9", pady=6).grid(row=i + 1, column=2, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=f"{mu:.3f}", font=("Arial", 10, "bold"), bg=bg_c, fg="#2C3E50", pady=6).grid(row=i + 1, column=3, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=u_m, font=("Arial", 10, "bold", "italic"), bg=bg_c, fg="#2980B9", pady=6).grid(row=i + 1, column=4, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text="-" if ms is None else f"{ms:.3f}", font=("Arial", 10, "bold"), bg=bg_c, fg="#2C3E50", pady=6).grid(row=i + 1, column=5, sticky="nsew", padx=1, pady=1)
            tk.Label(f_t, text=u_ms, font=("Arial", 10, "bold", "italic"), bg=bg_c, fg="#2980B9", pady=6).grid(row=i + 1, column=6, sticky="nsew", padx=1, pady=1)

        self.crear_esquema_momentos_cortantes_diseno(panel_central, {
            "vu_p": vu_p,
            "mu_p": mu_p,
            "vu_talon": vu_talon,
            "mu_talon": mu_talon,
            "vu_punta": vu_punta,
            "mu_punta": mu_punta
        })

        tk.Frame(panel_central, height=1, bg="#D5DBDB").pack(fill="x", padx=30, pady=5)

        f_inputs = tk.LabelFrame(panel_central, text=" Parámetros de Diseño y Propiedades de los Materiales ",
                                 bg=COLOR_PANEL, font=("Helvetica", 10, "bold"), fg=COLOR_TEXTO)
        f_inputs.pack(pady=(15, 20), padx=30, fill="x")

        campos = [
            ("Resistencia a la compresión del concreto (f'c) [kgf/cm²]", "fc", "210", True),
            ("Esfuerzo de fluencia del acero (fy) [kgf/cm²]", "fy", "4200", True),
            ("Módulo de elasticidad del concreto (Ec) [kgf/cm²]", "Ec", "218819.79", False),
            ("Módulo de elasticidad del acero (Es) [kgf/cm²]", "Es", "2040000", True),
            ("Recubrimiento de la pantalla (rp) [cm]", "rp", "5", True),
            ("Recubrimiento de la zapata (rz) [cm]", "rz", "7.5", True),
            ("Ancho de diseño (b) [cm]", "b_diseno", "100", True),
            ("Factor de flexión (ϕf)", "phi_f", "0.90", True),
            ("Factor de corte (ϕv)", "phi_v", "0.90", True),
            ("Factor β1", "beta_1", "0.85", True),
            ("Factor exposición severa (γe)", "gamma_e", "0.75", True)
        ]

        self.entradas_armados = {}
        self.crear_tabla_ingreso(
            f_inputs, campos, self.entradas_armados, getattr(self, 'datos_armados', {}),
            row_start=0, on_change={"fc": self.actualizar_ec}, anchos=[36, 10, 13, 12],
            sticky="", padx=20, pady=8
        )

        tk.Label(panel_central, text="", bg=COLOR_PANEL).pack(pady=5)

    def actualizar_ec(self, event=None):
        try:
            fc_val = float(self.entradas_armados["fc"].get())
            ec_val = 15100 * math.sqrt(fc_val)
            ent_ec = self.entradas_armados["Ec"]
            ent_ec.config(state="normal")
            ent_ec.delete(0, tk.END)
            ent_ec.insert(0, f"{ec_val:.2f}")
            ent_ec.config(state="readonly")
        except: pass

    def guardar_y_ir_calculo_armados(self):
        if not hasattr(self, 'datos_armados'): self.datos_armados = {}
        for key, entry in self.entradas_armados.items(): self.datos_armados[key] = entry.get()
        self.ir_a_calculo_armados_pantalla()

    def crear_selector_vista_armados(self, parent, actual):
        f_combobox = tk.Frame(parent, bg=COLOR_FONDO)
        f_combobox.pack(pady=10, fill="x")
        f_combo_centrar = tk.Frame(f_combobox, bg=COLOR_FONDO)
        f_combo_centrar.pack(expand=True)

        tk.Label(f_combo_centrar, text="Vista de Resultados:", bg=COLOR_FONDO,
                 font=("Arial", 10, "bold"), fg=COLOR_TEXTO).pack(side="left", padx=(10, 5))
        opciones_armados = [
            "1. Armados estructurales (Pantalla)",
            "2. Armados estructurales (Talón)",
            "3. Armados estructurales (Punta)"
        ]
        combo = ttk.Combobox(f_combo_centrar, values=opciones_armados, state="readonly", width=38)
        combo.current(actual)
        combo.pack(side="left", padx=5)

        def cambiar_vista_armados(event=None):
            seleccion = combo.get().strip().lower()
            for origen, destino in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u")):
                seleccion = seleccion.replace(origen, destino)
            if "pantalla" in seleccion and actual != 0:
                self.ir_a_calculo_armados_pantalla()
            elif "talon" in seleccion and actual != 1:
                self.ir_a_armados_talon()
            elif "punta" in seleccion and actual != 2:
                self.ir_a_armados_punta()

        combo.bind("<<ComboboxSelected>>", cambiar_vista_armados)
        return combo

    def _diametro_varilla_cm(self, texto_varilla):
        valor = float(texto_varilla.split('(')[1].split()[0])
        unidad = texto_varilla.split('(')[1].split()[1].replace(')', '').lower()
        return valor / 10.0 if unidad == "mm" else valor
# ==========================================
    # 14. PESTAÑA DE CÁLCULO ARMADOS PANTALLA
    # ==========================================
    def ir_a_calculo_armados_pantalla(self):
        self._volver_pestana_anterior = self.ir_a_calculo_armados_pantalla
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE ARMADOS ESTRUCTURALES", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="DISEÑO DE ARMADOS ESTRUCTURALES (PANTALLA)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg=COLOR_TEXT_H).pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A PARÁMETROS DE DISEÑO", command=self.ir_a_armados, bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior), bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="SIGUIENTE: RESUMEN DE ARMADOS ESTRUCTURALES >", command=self.ir_a_resumen_armados,
                  bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)
        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        cuerpo = tk.Frame(canvas_scroll, bg=COLOR_FONDO)
        cuerpo.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((self.contenedor.winfo_width()//2, 0), window=cuerpo, anchor="n")

        def on_canvas_resize(e): canvas_scroll.coords(canvas_window, (e.width // 2, 0))
        canvas_scroll.bind("<Configure>", on_canvas_resize)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_calculo(event): canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_calculo)

        self.combo_vista_armados = self.crear_selector_vista_armados(cuerpo, 0)

        self.cnt_centrado_calc = tk.Frame(cuerpo, bg=COLOR_FONDO)
        self.cnt_centrado_calc.pack(pady=10)

        if not hasattr(self, 'hp_inactiva_var'): self.hp_inactiva_var = tk.StringVar(value="2.50")
        if not hasattr(self, 'var_p'): self.var_p = tk.StringVar(value='φ 3/4" (19.05 mm)')
        if not hasattr(self, 'var_tem'): self.var_tem = tk.StringVar(value='φ 1/2" (12.70 mm)')
        if not hasattr(self, 'at_var'): self.at_var = tk.StringVar(value="0.13")

        self.opciones_var = ['φ 3/8" (9.53 mm)', 'φ 1/2" (12.70 mm)', 'φ 5/8" (15.88 mm)', 'φ 3/4" (19.05 mm)', 'φ 7/8" (22.23 mm)', 'φ 1" (25.40 mm)']

        tk.Label(self.cnt_centrado_calc, text="Dimensiones de Diseño - Pantalla", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(15, 5))

        f_102_borde = tk.Frame(self.cnt_centrado_calc, bg="#BDC3C7", bd=1, relief="solid")
        f_102_borde.pack(pady=5, fill="x", padx=20)

        try:
            val_H_m = float(self.datos_geo["H"])
            bpan_cm = float(self.datos_geo["b1"]) * 100
            val_ec_cm = float(self.datos_geo["ec"]) * 100
            hp_cm = bpan_cm + val_ec_cm
            b_diseno_m = float(self.datos_armados["b_diseno"]) / 100.0
        except Exception as e:
            tk.Label(self.cnt_centrado_calc, text=f"Complete primero la geometría del muro. ({e})",
                     fg="red", font=("Arial", 11), bg=COLOR_FONDO).pack(pady=20)
            return

        def crear_fila_dim(f_parent, r, sim, val, uni, desc):
            bg_c = "#FFFFFF" if r % 2 == 0 else "#F8F9FA"
            f_row = tk.Frame(f_parent, bg=bg_c)
            f_row.pack(fill="x", padx=1, pady=1)
            tk.Label(f_row, text=sim, font=("Arial", 9, "bold"), bg=bg_c, fg=COLOR_TEXTO, width=12, anchor="e").pack(side="left", padx=5, pady=4)
            if isinstance(val, tk.StringVar):
                e = tk.Entry(f_row, textvariable=val, font=("Arial", 9), justify="center", width=12, bd=1, relief="solid")
                e.pack(side="left", padx=5)
                e.bind("<KeyRelease>", lambda e: self.dibujar_tablas_calculo_pantalla())
            else:
                tk.Label(f_row, text=val, font=("Arial", 9, "bold"), fg="#2C3E50", bg=bg_c, width=12).pack(side="left", padx=5)
            tk.Label(f_row, text=uni, font=("Arial", 9, "bold"), bg=bg_c, fg="#2980B9", width=8).pack(side="left", padx=5)
            tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)

        crear_fila_dim(f_102_borde, 0, "lP=H:", f"{val_H_m:.2f}", "m", "Longitud de la viga de diseño")
        crear_fila_dim(f_102_borde, 1, "bpan:", f"{bpan_cm:.0f}", "cm", "Base - Pantalla")
        crear_fila_dim(f_102_borde, 2, "ec:", f"{val_ec_cm:.0f}", "cm", "Espesor - Corona")
        crear_fila_dim(f_102_borde, 3, "hp:", f"{hp_cm:.0f}", "cm", "Altura viga de diseño")
        crear_fila_dim(f_102_borde, 4, "b:", f"{b_diseno_m:.2f}", "m", "Ancho para elementos")
        crear_fila_dim(f_102_borde, 5, "H:", self.hp_inactiva_var, "m", "Altura H")
        crear_fila_dim(f_102_borde, 6, "at:", self.at_var, "m", "Ancho tributario de diseño")

        self.frame_resultados_dinamicos = tk.Frame(self.cnt_centrado_calc, bg=COLOR_FONDO)
        self.frame_resultados_dinamicos.pack(fill="both", expand=True)
        self.dibujar_tablas_calculo_pantalla()

    def dibujar_tablas_calculo_pantalla(self):
        for w in self.frame_resultados_dinamicos.winfo_children():
            w.destroy()

        def crear_tabla_estetica(parent, filas):
            f_borde = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
            f_borde.pack(pady=5, fill="x", padx=20)
            has_status = any(len(row) > 4 for row in filas)
            for i, row in enumerate(filas):
                sim, val, uni, desc = row[0], row[1], row[2], row[3]
                est = row[4] if len(row) > 4 else None
                bg_c = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                f_row = tk.Frame(f_borde, bg=bg_c)
                f_row.pack(fill="x", padx=1, pady=1)
                tk.Label(f_row, text=sim, font=("Arial", 9, "bold"), bg=bg_c, fg="#2C3E50", anchor="e", width=15).pack(side="left", padx=5, pady=4)
                tk.Label(f_row, text=val, font=("Arial", 9, "bold"), fg="#2C3E50", bg=bg_c, width=15).pack(side="left", padx=5)
                tk.Label(f_row, text=uni, font=("Arial", 9), bg=bg_c, fg="#2980B9", width=8).pack(side="left", padx=5)
                if has_status:
                    if est is not None:
                        tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)
                        es_cumple = str(est).strip().lower() == "cumple"
                        c_bg = "#D5F5E3" if es_cumple else "#FADBD8"
                        c_fg = "#196F3D" if es_cumple else "#922B21"
                        tk.Label(f_row, text=est, font=("Arial", 9, "bold"), bg=c_bg, fg=c_fg, width=12, relief="solid", bd=1).pack(side="right", padx=10, pady=2)
                    else:
                        tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)
                else:
                    tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)

        def diametro_cm(texto, default):
            try:
                return self._diametro_varilla_cm(texto)
            except Exception:
                return default

        try:
            phi_p_cm = diametro_cm(self.var_p.get(), 1.905)
            phi_tem_p_cm = diametro_cm(self.var_tem.get(), 1.270)
            hp_inactiva_m = float(self.hp_inactiva_var.get()) if hasattr(self, 'hp_inactiva_var') else 0.0
            at_m = float(self.at_var.get()) if hasattr(self, 'at_var') else 0.13

            mu_p_kNm = float(self.datos_esfuerzos.get("mu_p", 0.0))
            vu_p_kN = float(self.datos_esfuerzos.get("vu_p", 0.0))

            mu_p_kgfcm = mu_p_kNm * 10197.162
            mu_p_tm = mu_p_kNm * 0.1019716
            vu_p_tm = vu_p_kN * 0.1019716

            fc = float(self.datos_armados.get("fc", 0.0))
            fy = float(self.datos_armados.get("fy", 0.0))
            rp = float(self.datos_armados.get("rp", 0.0))
            b = float(self.datos_armados.get("b_diseno", 0.0))
            phi_f = float(self.datos_armados.get("phi_f", 0.0))
            phi_v = float(self.datos_armados.get("phi_v", 0.0))
            gamma_e = float(self.datos_armados.get("gamma_e", 0.0))
            es_acero = float(self.datos_armados.get("Es", 0.0))

            val_H_m = float(self.datos_geo.get("H", 0.0))
            bpan_cm = float(self.datos_geo.get("b1", 0.0)) * 100.0
            ec_cm = float(self.datos_geo.get("ec", 0.0)) * 100.0
            hp_cm = bpan_cm + ec_cm

            asv_p = math.pi * (phi_p_cm ** 2) / 4.0
            zp = rp + (phi_p_cm / 2.0)
            dp = hp_cm - zp

            a_val = 0.5
            b_coef = -2.0 * dp
            denom_c = 0.85 * fc * b * phi_f
            c_coef = (2.0 * mu_p_kgfcm) / denom_c if denom_c > 0 else 0.0

            discriminante = (b_coef ** 2) - (4 * a_val * c_coef)
            if discriminante >= 0:
                a1p = (-b_coef + math.sqrt(discriminante)) / (2 * a_val)
                a2p = (-b_coef - math.sqrt(discriminante)) / (2 * a_val)
            else:
                a1p, a2p = 0.0, 0.0

            a_usar = a2p if (a2p > 0 and a2p < dp) else a1p

            denom_as = phi_f * fy * (dp - a_usar / 2.0)
            as_p = mu_p_kgfcm / denom_as if denom_as > 0 else 0.0
            as_p_cm = as_p / 100.0 if as_p > 0 else 0.0
            sp = (asv_p / as_p_cm) if as_p_cm > 0 else 0.0

            fr_p = 2.01 * math.sqrt(fc)
            sp_mod = b * (hp_cm ** 2) / 6.0
            mcr_p_tm = (1.1 * fr_p * sp_mod) / 100000.0
            m_133 = 1.33 * mu_p_tm
            estado_momento = "Cumple" if mu_p_tm >= min(mcr_p_tm, m_133) else "No Cumple"

            h_tem_p_cm = (val_H_m * 100.0) - (hp_inactiva_m * 100.0)
            e_prom_cm = (hp_cm + ec_cm) / 2.0
            term_inf = 2 * (h_tem_p_cm + e_prom_cm)
            astem_p = (0.18 * h_tem_p_cm * e_prom_cm) / term_inf if term_inf > 0 else 0.0
            as_inf_p, as_sup_p = 0.11 * as_p, 0.6 * as_p
            estado_limites_tem = "Cumple" if as_inf_p <= astem_p <= as_sup_p else "No Cumple"
            asv_tem_p = math.pi * (phi_tem_p_cm ** 2) / 4.0
            stem_p = (asv_tem_p / astem_p) * 100.0 if astem_p > 0 else 0.0
            smax_tem_p, smax_aashto = 3 * e_prom_cm, 45.72
            estado_sep_tem = "Cumple" if stem_p <= min(smax_tem_p, smax_aashto) else "No Cumple"

            ms_p_kNm = float(self.datos_esfuerzos.get("ms_p", 0.0))
            ms_p_tm = ms_p_kNm * 0.1019716
            ms_d_tm = ms_p_tm * at_m

            ec_calc = 15100 * math.sqrt(fc)
            n_mod = es_acero / ec_calc if ec_calc > 0 else 0.0
            astc = n_mod * asv_p

            b_fis = at_m * 100.0
            A_quad = b_fis / 2.0
            B_quad = astc
            C_quad = -astc * dp
            disc_fis = (B_quad ** 2) - (4 * A_quad * C_quad)

            if disc_fis >= 0 and A_quad > 0:
                y1 = (-B_quad + math.sqrt(disc_fis)) / (2 * A_quad)
                y2 = (-B_quad - math.sqrt(disc_fis)) / (2 * A_quad)
            else:
                y1, y2 = 0.0, 0.0

            jd = dp - y1 / 3.0
            fss = (ms_d_tm * 100000) / (jd * asv_p) if jd > 0 and asv_p > 0 else 0.0
            beta_s = 1 + (zp / (0.7 * (hp_cm - zp))) if (hp_cm - zp) > 0 else 0.0
            f_smaxA_den = beta_s * fss
            smax_A = ((125000 * gamma_e) / f_smaxA_den) - 2 * zp if f_smaxA_den > 0 else 0.0
            estado_fis = "Cumple" if sp <= smax_A else "No Cumple"

            dv_p = dp - a_usar / 2.0
            estado_dv = "Cumple" if dv_p > max(0.9 * dp, 0.72 * hp_cm) else "No Cumple"
            eps_s = ((mu_p_kgfcm / dv_p) + (vu_p_tm * 1000.0)) / (es_acero * as_p) if (es_acero * as_p) > 0 else 0.0
            sx_in = dv_p / 2.54
            sxe_in = sx_in * 1.38 / (0.75 + 0.63)
            estado_sxe = "Cumple" if 12.0 <= sxe_in <= 80.0 else "No Cumple"
            beta_v = (4.8 / (1 + 750 * eps_s)) * (51 / (39 + sxe_in))
            vc_t = 0.265 * beta_v * math.sqrt(fc) * b * dv_p / 1000.0
            vn_t = min(vc_t, (0.25 * fc * b * dv_p / 1000.0))
            vr_t = phi_v * vn_t
            estado_corte = "Cumple" if vu_p_tm < vr_t else "No Cumple"

        except Exception as e:
            tk.Label(self.frame_resultados_dinamicos, text=f"Faltan calcular esfuerzos previos... ({e})", fg="#7f8c8d", font=("Arial", 10, "italic"), bg=COLOR_FONDO).pack(pady=10)
            return

        tk.Label(self.frame_resultados_dinamicos, text="Acero por flexión", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(25, 5))

        f_cb_p = tk.Frame(self.frame_resultados_dinamicos, bg=COLOR_FONDO)
        f_cb_p.pack(pady=5)
        tk.Label(f_cb_p, text="Diámetro varilla principal (φP):", font=("Arial", 10, "bold"), bg=COLOR_FONDO).pack(side="left")
        cb_p = ttk.Combobox(f_cb_p, textvariable=self.var_p, values=self.opciones_var, state="readonly", width=20, justify="center")
        cb_p.pack(side="left", padx=10)
        cb_p.bind("<<ComboboxSelected>>", lambda e: self.dibujar_tablas_calculo_pantalla())

        f_flx = [
            ("d P =", f"{dp:.3f}", "cm", "Peralte efectivo"),
            ("a1 P =", f"{a1p:.3f}", "cm", "Primera raíz de Whitney"),
            ("a2 P =", f"{a2p:.3f}", "cm", "Segunda raíz de Whitney"),
            ("As P =", f"{as_p:.3f}", "cm²/m", "Cantidad de acero por m"),
            ("s P =", f"{sp:.3f}", "cm", "Separación calculada φP")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_flx)

        tk.Label(self.frame_resultados_dinamicos, text="Acero mínimo", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_min = [
            ("fr P =", f"{fr_p:.3f}", "kgf/cm²", "Módulo de ruptura del concreto"),
            ("S P =", f"{sp_mod:.3f}", "cm²", "Módulo de sección"),
            ("Mcr P =", f"{mcr_p_tm:.3f}", "tonf·m", "Momento de agrietamiento"),
            ("1.33 Mu P =", f"{m_133:.3f}", "tonf·m", "1.33 veces Mu P")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_min)

        f_res_flx = tk.Frame(self.frame_resultados_dinamicos, bg="#EAF2F8", relief="solid", bd=1)
        f_res_flx.pack(pady=15, padx=20, fill="x")
        tk.Label(f_res_flx, text=f"φP = {phi_p_cm*10.0:.2f} mm  @  s P = {sp:.3f} cm", font=("Arial", 12, "bold"), bg="#EAF2F8", fg="#21618C").pack(pady=10)

        f_tmp_header = tk.Frame(self.frame_resultados_dinamicos, bg=COLOR_FONDO)
        f_tmp_header.pack(pady=(25, 5))
        tk.Label(f_tmp_header, text="Acero por temperatura", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        tk.Label(f_tmp_header, text="  (φtemP:", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        cb_tem = ttk.Combobox(f_tmp_header, textvariable=self.var_tem, values=self.opciones_var, state="readonly", width=15, justify="center")
        cb_tem.pack(side="left", padx=5)
        cb_tem.bind("<<ComboboxSelected>>", lambda e: self.dibujar_tablas_calculo_pantalla())
        tk.Label(f_tmp_header, text=")", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")

        f_tmp = [
            ("Htem P =", f"{h_tem_p_cm:.3f}", "cm", "Altura de diseño por temperatura"),
            ("e prom =", f"{e_prom_cm:.3f}", "cm", "Espesor promedio"),
            ("Astem P =", f"{astem_p:.3f}", "cm²/m", "Acero por temperatura (Cada cara)", estado_limites_tem),
            ("AsINF P =", f"{as_inf_p:.3f}", "cm²/m", "Límite inferior AASHTO"),
            ("AsSUP P =", f"{as_sup_p:.3f}", "cm²/m", "Límite superior AASHTO")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_tmp)

        tk.Label(self.frame_resultados_dinamicos, text="Separación por temperatura", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_tmp2 = [
            ("stem P =", f"{stem_p:.3f}", "cm", "Separación calculada temperatura", estado_sep_tem),
            ("smax tem P=", f"{smax_tem_p:.3f}", "cm", "Límite geométrico (3 * e prom)"),
            ("smax AASHTO=", f"{smax_aashto:.3f}", "cm", "Límite normativo (18 in)")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_tmp2)

        f_res_tmp = tk.Frame(self.frame_resultados_dinamicos, bg="#EAF2F8", relief="solid", bd=1)
        f_res_tmp.pack(pady=15, padx=20, fill="x")
        tk.Label(f_res_tmp, text=f"φtemP = {phi_tem_p_cm*10.0:.2f} mm  @  stem P = {stem_p:.3f} cm", font=("Arial", 12, "bold"), bg="#EAF2F8", fg="#21618C").pack(pady=10)

        self.res_armado_pantalla = {
            "principal": self.var_p.get(),
            "sep_principal": sp,
            "temperatura": self.var_tem.get(),
            "sep_temperatura": stem_p
        }

        tk.Label(self.frame_resultados_dinamicos, text="Revisión de fisuración", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(25, 5))
        f_fis = [
            ("Ms P =", f"{ms_p_tm:.3f}", "tonf·m", "Momento de servicio"),
            ("at =", f"{at_m:.3f}", "m", "Ancho tributario efectivo"),
            ("Ms D =", f"{ms_d_tm:.3f}", "tonf·m", "Momento de diseño en servicio"),
            ("n =", f"{n_mod:.3f}", "-", "Relación modular Es/Ec"),
            ("zc P =", f"{zp:.3f}", "cm", "Recubrimiento al centroide"),
            ("dc P =", f"{dp:.3f}", "cm", "Peralte efectivo"),
            ("Astc =", f"{astc:.3f}", "cm²", "Área transformada"),
            ("y1 =", f"{y1:.3f}", "cm", "Primera raíz eje neutro agrietado"),
            ("y2 =", f"{y2:.3f}", "cm", "Segunda raíz eje neutro agrietado"),
            ("jd =", f"{jd:.3f}", "cm", "Brazo del par interno"),
            ("fss =", f"{fss:.0f}", "kgf/cm²", "Esfuerzo del acero en servicio"),
            ("γe =", f"{gamma_e:.2f}", "-", "Factor de exposición severa"),
            ("βs =", f"{beta_s:.3f}", "-", "Factor de geometría de sección"),
            ("smax A =", f"{smax_A:.3f}", "cm", "Separación máxima permitida normativa", estado_fis)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_fis)

        tk.Label(self.frame_resultados_dinamicos, text="Revisión por corte", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(25, 5))
        f_cor = [
            ("Vu P =", f"{vu_p_tm:.3f}", "tonf", "Cortante actuante"),
            ("dv P =", f"{dv_p:.3f}", "cm", "Peralte de corte efectivo", estado_dv)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_cor)

        tk.Label(self.frame_resultados_dinamicos, text="Cálculo de β", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_beta = [
            ("l P =", f"{val_H_m:.3f}", "m", "Longitud de la viga"),
            ("εs =", f"{eps_s:.6f}", "-", "Deformación unitaria del refuerzo"),
            ("s x =", f"{sx_in:.3f}", "in", "Parámetro espaciamiento de grietas"),
            ("s xe =", f"{sxe_in:.3f}", "in", "Espaciamiento equivalente factor tamaño", estado_sxe),
            ("βv =", f"{beta_v:.3f}", "-", "Factor resistencia tracción diagonal")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_beta)

        tk.Label(self.frame_resultados_dinamicos, text="Resistencia al cortante", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_res_cor = [
            ("Vc =", f"{vc_t:.3f}", "tonf", "Cortante resistente del concreto"),
            ("VN =", f"{vn_t:.3f}", "tonf", "Resistencia nominal a cortante"),
            ("VRP =", f"{vr_t:.3f}", "tonf", "Resistencia real al cortante", estado_corte)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos, f_res_cor)

    # ==========================================
    # 15. PESTAÑA DE DISEÑO DE ARMADOS TALÓN
    # ==========================================
    def ir_a_armados_talon(self):
        self._volver_pestana_anterior = self.ir_a_armados_talon
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE ARMADOS ESTRUCTURALES", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="DISEÑO DE ARMADOS ESTRUCTURALES (TALÓN)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg=COLOR_TEXT_H).pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A PARÁMETROS DE DISEÑO", command=self.ir_a_armados, bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior), bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="SIGUIENTE: RESUMEN DE ARMADOS ESTRUCTURALES >", command=self.ir_a_resumen_armados,
                  bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        cuerpo = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        cuerpo.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((self.contenedor.winfo_width()//2, 0), window=cuerpo, anchor="n")

        def on_canvas_resize(e): canvas_scroll.coords(canvas_window, (e.width // 2, 0))
        canvas_scroll.bind("<Configure>", on_canvas_resize)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_calculo_talon(event): canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_calculo_talon)

        self.combo_vista_armados = self.crear_selector_vista_armados(cuerpo, 1)

        self.cnt_centrado_calc_talon = tk.Frame(cuerpo, bg=COLOR_FONDO)
        self.cnt_centrado_calc_talon.pack(pady=10)

        if not hasattr(self, 'var_p_talon'): self.var_p_talon = tk.StringVar(value='φ 5/8" (15.88 mm)')
        if not hasattr(self, 'var_tem_talon'): self.var_tem_talon = tk.StringVar(value='φ 1/2" (12.70 mm)')
        if not hasattr(self, 'at_talon_var'): self.at_talon_var = tk.StringVar(value="0.160")

        self.opciones_var = ['φ 3/8" (9.53 mm)', 'φ 1/2" (12.70 mm)', 'φ 5/8" (15.88 mm)', 'φ 3/4" (19.05 mm)', 'φ 7/8" (22.23 mm)', 'φ 1" (25.40 mm)']

        tk.Label(self.cnt_centrado_calc_talon, text="Dimensiones de Diseño - Talón", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(15, 5))

        f_dim_borde = tk.Frame(self.cnt_centrado_calc_talon, bg="#BDC3C7", bd=1, relief="solid")
        f_dim_borde.pack(pady=5, fill="x", padx=20)

        try:
            val_eb_m = float(self.datos_geo["eb"])
            val_bt_m = float(self.datos_geo["bt"])
            val_B_m = float(self.datos_geo["B"])
            rz_cm = float(self.datos_armados["rz"])
        except Exception as e:
            tk.Label(self.cnt_centrado_calc_talon, text=f"Complete primero geometría y parámetros de armados. ({e})",
                     fg="red", font=("Arial", 11), bg=COLOR_FONDO).pack(pady=20)
            return

        def crear_fila_dim(f_parent, r, sim, val, uni, desc):
            bg_c = "#FFFFFF" if r % 2 == 0 else "#F8F9FA"
            f_row = tk.Frame(f_parent, bg=bg_c)
            f_row.pack(fill="x", padx=1, pady=1)
            tk.Label(f_row, text=sim, font=("Arial", 9, "bold"), bg=bg_c, fg=COLOR_TEXTO, width=12, anchor="e").pack(side="left", padx=5, pady=4)
            if isinstance(val, tk.StringVar):
                e = tk.Entry(f_row, textvariable=val, font=("Arial", 9), justify="center", width=12, bd=1, relief="solid")
                e.pack(side="left", padx=5)
                e.bind("<KeyRelease>", lambda e: self.dibujar_tablas_calculo_talon())
            else:
                tk.Label(f_row, text=val, font=("Arial", 9, "bold"), fg="#2C3E50", bg=bg_c, width=12).pack(side="left", padx=5)
            tk.Label(f_row, text=uni, font=("Arial", 9, "bold"), bg=bg_c, fg="#2980B9", width=8).pack(side="left", padx=5)
            tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)

        crear_fila_dim(f_dim_borde, 0, "hC:", f"{val_eb_m:.3f}", "m", "Altura de la cimentación")
        crear_fila_dim(f_dim_borde, 1, "rz:", f"{rz_cm:.1f}", "cm", "Recubrimiento de la zapata")
        crear_fila_dim(f_dim_borde, 2, "φfz:", "0.90", "-", "Factor de reducción para la cimentación")
        crear_fila_dim(f_dim_borde, 3, "ltal:", f"{val_bt_m:.3f}", "m", "Longitud del talón")
        crear_fila_dim(f_dim_borde, 4, "BC:", f"{val_B_m:.3f}", "m", "Base de la cimentación")
        crear_fila_dim(f_dim_borde, 5, "at:", self.at_talon_var, "m", "Ancho tributario de diseño")

        self.frame_resultados_dinamicos_talon = tk.Frame(self.cnt_centrado_calc_talon, bg=COLOR_FONDO)
        self.frame_resultados_dinamicos_talon.pack(fill="both", expand=True)

        self.dibujar_tablas_calculo_talon()

    def dibujar_tablas_calculo_talon(self):
        for w in self.frame_resultados_dinamicos_talon.winfo_children():
            w.destroy()

        def crear_tabla_estetica(parent, filas):
            f_borde = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
            f_borde.pack(pady=5, fill="x", padx=20)
            has_status = any(len(row) > 4 for row in filas)
            for i, row in enumerate(filas):
                sim, val, uni, desc = row[0], row[1], row[2], row[3]
                est = row[4] if len(row) > 4 else None
                bg_c = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                f_row = tk.Frame(f_borde, bg=bg_c)
                f_row.pack(fill="x", padx=1, pady=1)
                tk.Label(f_row, text=sim, font=("Arial", 9, "bold"), bg=bg_c, fg="#2C3E50", anchor="e", width=15).pack(side="left", padx=5, pady=4)
                tk.Label(f_row, text=val, font=("Arial", 9, "bold"), fg="#2C3E50", bg=bg_c, width=15).pack(side="left", padx=5)
                tk.Label(f_row, text=uni, font=("Arial", 9), bg=bg_c, fg="#2980B9", width=8).pack(side="left", padx=5)
                if has_status:
                    if est is not None:
                        tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)
                        es_cumple = str(est).strip().lower() == "cumple"
                        c_bg = "#D5F5E3" if es_cumple else "#FADBD8"
                        c_fg = "#196F3D" if es_cumple else "#922B21"
                        tk.Label(f_row, text=est, font=("Arial", 9, "bold"), bg=c_bg, fg=c_fg, width=12, relief="solid", bd=1).pack(side="right", padx=10, pady=2)
                    else:
                        tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)
                else:
                    tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)

        def diametro_cm(texto, default):
            try:
                return self._diametro_varilla_cm(texto)
            except Exception:
                return default

        try:
            phi_c_cm = diametro_cm(self.var_p_talon.get(), 1.588)
            phi_tem_c_cm = diametro_cm(self.var_tem_talon.get(), 1.270)

            mu_c_kNm = float(self.datos_esfuerzos.get("mu_talon", 0.0))
            mu_c_kgfcm = mu_c_kNm * 10197.162
            mu_c_tm = mu_c_kNm * 0.1019716

            vu_c_kN = float(self.datos_esfuerzos.get("vu_talon", 0.0))
            vu_c_tm = vu_c_kN * 0.1019716

            fc = float(self.datos_armados.get("fc", 0.0))
            fy = float(self.datos_armados.get("fy", 0.0))
            rz = float(self.datos_armados.get("rz", 0.0))
            b = float(self.datos_armados.get("b_diseno", 0.0))
            phi_fz = 0.90
            phi_v = float(self.datos_armados.get("phi_v", 0.0))
            beta_1 = float(self.datos_armados.get("beta_1", 0.0))

            val_eb_m = float(self.datos_geo.get("eb", 0.0))
            val_bt_m = float(self.datos_geo.get("bt", 0.0))
            val_B_m = float(self.datos_geo.get("B", 0.0))
            val_B_cm = val_B_m * 100.0
            hc_cm = val_eb_m * 100.0

            asv_c = math.pi * (phi_c_cm ** 2) / 4.0
            zc = rz + (phi_c_cm / 2.0)
            dc = hc_cm - zc

            a_val = 0.5
            b_coef = -2.0 * dc
            denom_c = 0.85 * fc * b * phi_fz
            c_coef = (2.0 * mu_c_kgfcm) / denom_c if denom_c > 0 else 0.0

            discriminante = (b_coef ** 2) - (4 * a_val * c_coef)
            if discriminante >= 0:
                a1c = (-b_coef + math.sqrt(discriminante)) / (2 * a_val)
                a2c = (-b_coef - math.sqrt(discriminante)) / (2 * a_val)
            else:
                a1c, a2c = 0.0, 0.0

            a_usar = a2c if (a2c > 0 and a2c < dc) else a1c

            denom_as = phi_fz * fy * (dc - a_usar / 2.0)
            as_c = mu_c_kgfcm / denom_as if denom_as > 0 else 0.0
            as_c_cm = as_c / 100.0 if as_c > 0 else 0.0
            sc = (asv_c / as_c_cm) * 100.0 if as_c_cm > 0 else 0.0

            c_c = a_usar / beta_1 if beta_1 > 0 else 0.0
            phi_calc = 0.65 + 0.15 * ((dc / c_c) - 1) if c_c > 0 else 0.0
            estado_phi = "Cumple" if phi_calc >= phi_fz else "No Cumple"

            fr_c = 2.01 * math.sqrt(fc)
            sc_mod = b * (hc_cm ** 2) / 6.0
            mcr_c_tm = 1.1 * (fr_c * sc_mod) / 100000.0
            m_133_c = 1.33 * mu_c_tm
            estado_momento = "Cumple" if mu_c_tm >= min(mcr_c_tm, m_133_c) else "No Cumple"

            h_tem_c = val_B_cm
            term_inf_c = 2 * (h_tem_c + hc_cm)
            astem_c = (0.18 * h_tem_c * hc_cm) / term_inf_c if term_inf_c > 0 else 0.0
            as_inf_c, as_sup_c = 0.11 * as_c_cm, 0.6 * as_c_cm
            estado_limites_tem = "Cumple" if as_inf_c <= astem_c <= as_sup_c else "No Cumple"
            asv_tem_c = math.pi * (phi_tem_c_cm ** 2) / 4.0
            stem_c = (asv_tem_c / astem_c) * 100.0 if astem_c > 0 else 0.0
            smax_tem_c = 30.0
            estado_sep_tem = "Cumple" if stem_c <= smax_tem_c else "No Cumple"

            dv_c = dc - a_usar / 2.0
            estado_dv_c = "Cumple" if dv_c > max(0.9 * dc, 0.72 * hc_cm) else "No Cumple"
            beta_c = 2.0 if val_bt_m * 100.0 < 3.0 * dv_c else 1.75
            vc_c_tm = 0.53 * beta_c * math.sqrt(fc) * b * dv_c / 1000.0
            vn1_c = vc_c_tm
            vn2_c = 0.25 * fc * b * dv_c / 1000.0
            vn_c_tm = min(vn1_c, vn2_c)
            vr_c_tm = phi_v * vn_c_tm
            estado_corte = "Cumple" if vu_c_tm < vr_c_tm else "No Cumple"

        except Exception as e:
            tk.Label(self.frame_resultados_dinamicos_talon, text=f"Faltan calcular esfuerzos previos... ({e})", fg="#7f8c8d", font=("Arial", 10, "italic"), bg=COLOR_FONDO).pack(pady=10)
            return

        f_cb_p = tk.Frame(self.frame_resultados_dinamicos_talon, bg=COLOR_FONDO)
        f_cb_p.pack(pady=(25, 5))
        tk.Label(f_cb_p, text="Acero por flexión", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        tk.Label(f_cb_p, text="  (φC:", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        cb_p = ttk.Combobox(f_cb_p, textvariable=self.var_p_talon, values=self.opciones_var, state="readonly", width=15, justify="center")
        cb_p.pack(side="left", padx=5)
        cb_p.bind("<<ComboboxSelected>>", lambda e: self.dibujar_tablas_calculo_talon())
        tk.Label(f_cb_p, text=")", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")

        f_flx = [
            ("d C =", f"{dc:.3f}", "cm", "Peralte efectivo"),
            ("a1 C =", f"{a1c:.3f}", "cm", "Primera raíz de Whitney"),
            ("a2 C =", f"{a2c:.3f}", "cm", "Segunda raíz de Whitney"),
            ("As C =", f"{as_c_cm:.3f}", "cm²/m", "Cantidad de acero por m"),
            ("s C =", f"{sc:.3f}", "cm", "Separación calculada φC"),
            ("c C =", f"{c_c:.3f}", "cm", "Profundidad del eje neutro"),
            ("φ =", f"{phi_calc:.3f}", "-", "Factor de resistencia", estado_phi)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_talon, f_flx)

        tk.Label(self.frame_resultados_dinamicos_talon, text="Acero mínimo", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_min = [
            ("fr C =", f"{fr_c:.3f}", "kgf/cm²", "Módulo de ruptura del concreto"),
            ("S C =", f"{sc_mod:.3f}", "cm³", "Módulo de sección"),
            ("Mcr C =", f"{mcr_c_tm:.3f}", "tonf·m", "Momento de agrietamiento"),
            ("1.33 Mu C =", f"{m_133_c:.3f}", "tonf·m", "Mayoración del momento último")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_talon, f_min)

        f_res_flx = tk.Frame(self.frame_resultados_dinamicos_talon, bg="#EAF2F8", relief="solid", bd=1)
        f_res_flx.pack(pady=15, padx=20, fill="x")
        tk.Label(f_res_flx, text=f"φC = {phi_c_cm*10.0:.2f} mm  @  s C = {sc:.3f} cm", font=("Arial", 12, "bold"), bg="#EAF2F8", fg="#21618C").pack(pady=10)

        f_tmp_header = tk.Frame(self.frame_resultados_dinamicos_talon, bg=COLOR_FONDO)
        f_tmp_header.pack(pady=(25, 5))
        tk.Label(f_tmp_header, text="Acero por temperatura", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        tk.Label(f_tmp_header, text="  (φtemC:", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        cb_tem = ttk.Combobox(f_tmp_header, textvariable=self.var_tem_talon, values=self.opciones_var, state="readonly", width=15, justify="center")
        cb_tem.pack(side="left", padx=5)
        cb_tem.bind("<<ComboboxSelected>>", lambda e: self.dibujar_tablas_calculo_talon())
        tk.Label(f_tmp_header, text=")", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")

        f_tmp = [
            ("Htem C =", f"{h_tem_c:.0f}", "cm", "Altura para el diseño por temperatura"),
            ("h C =", f"{hc_cm:.0f}", "cm", "Espesor promedio"),
            ("Astem C =", f"{astem_c:.3f}", "cm²/m", "Acero por contracción y temperatura"),
            ("AsINF C =", f"{as_inf_c:.3f}", "cm²/m", "Límite inferior"),
            ("AsSUP C =", f"{as_sup_c:.3f}", "cm²/m", "Límite superior", estado_limites_tem)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_talon, f_tmp)

        tk.Label(self.frame_resultados_dinamicos_talon, text="Separación por temperatura", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_tmp2 = [
            ("stem C =", f"{stem_c:.2f}", "cm", "Separación del acero por temperatura", estado_sep_tem),
            ("smax tem C =", f"{smax_tem_c:.2f}", "cm", "Separación máxima acero por temperatura")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_talon, f_tmp2)

        f_res_tmp = tk.Frame(self.frame_resultados_dinamicos_talon, bg="#EAF2F8", relief="solid", bd=1)
        f_res_tmp.pack(pady=15, padx=20, fill="x")
        tk.Label(f_res_tmp, text=f"φtemC = {phi_tem_c_cm*10.0:.1f} mm  @  stem C = {stem_c:.2f} cm", font=("Arial", 12, "bold"), bg="#EAF2F8", fg="#21618C").pack(pady=10)

        self.res_armado_talon = {
            "principal": self.var_p_talon.get(),
            "sep_principal": sc,
            "temperatura": self.var_tem_talon.get(),
            "sep_temperatura": stem_c
        }

        tk.Label(self.frame_resultados_dinamicos_talon, text="Revisión por corte", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(25, 5))
        f_cor = [
            ("Vu C =", f"{vu_c_tm:.2f}", "tonf", "Cortante actuante"),
            ("b =", f"{b:.0f}", "cm", "Ancho de diseño"),
            ("d C =", f"{dc:.3f}", "cm", "Peralte efectivo"),
            ("dv C =", f"{dv_c:.3f}", "cm", "Peralte de corte efectivo", estado_dv_c)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_talon, f_cor)

        tk.Label(self.frame_resultados_dinamicos_talon, text="Cálculo de β", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_beta = [
            ("β C =", f"{beta_c:.2f}", "-", "Factor de cálculo"),
            ("Vc C =", f"{vc_c_tm:.3f}", "tonf", "Cortante resistente del concreto"),
            ("VN C =", f"{vn_c_tm:.3f}", "tonf", "Resistencia nominal a cortante"),
            ("VR C =", f"{vr_c_tm:.3f}", "tonf", "Resistencia real al cortante", estado_corte)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_talon, f_beta)

    # ==========================================
    # 16. PESTAÑA DE DISEÑO DE ARMADOS PUNTA
    # ==========================================
    def ir_a_armados_punta(self):
        self._volver_pestana_anterior = self.ir_a_armados_punta
        self.limpiar_contenedor()
        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE ARMADOS ESTRUCTURALES", font=("Helvetica", 9, "bold"), bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="DISEÑO DE ARMADOS ESTRUCTURALES (PUNTA)", font=("Helvetica", 16, "bold"), bg=COLOR_HEADER, fg=COLOR_TEXT_H).pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A PARÁMETROS DE DISEÑO", command=self.ir_a_armados, bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior), bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal, bg="#2c3e50", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="SIGUIENTE: RESUMEN DE ARMADOS ESTRUCTURALES >", command=self.ir_a_resumen_armados,
                  bg=COLOR_ACCION, fg="white", font=("Arial", 10, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)

        frame_scroll_area = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        frame_scroll_area.pack(side="top", fill="both", expand=True)

        canvas_scroll = tk.Canvas(frame_scroll_area, bg=COLOR_FONDO, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll_area, orient="vertical", command=canvas_scroll.yview)
        cuerpo = tk.Frame(canvas_scroll, bg=COLOR_FONDO)

        cuerpo.bind("<Configure>", lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all")))
        canvas_window = canvas_scroll.create_window((self.contenedor.winfo_width()//2, 0), window=cuerpo, anchor="n")

        def on_canvas_resize(e): canvas_scroll.coords(canvas_window, (e.width // 2, 0))
        canvas_scroll.bind("<Configure>", on_canvas_resize)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        def _on_mousewheel_calculo_punta(event): canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas_scroll.bind_all("<MouseWheel>", _on_mousewheel_calculo_punta)

        self.combo_vista_armados = self.crear_selector_vista_armados(cuerpo, 2)

        self.cnt_centrado_calc_punta = tk.Frame(cuerpo, bg=COLOR_FONDO, width=850)
        self.cnt_centrado_calc_punta.pack(pady=10)

        if not hasattr(self, 'var_p_punta'): self.var_p_punta = tk.StringVar(value='φ 1/2" (12.70 mm)')
        self.opciones_var = ['φ 3/8" (9.53 mm)', 'φ 1/2" (12.70 mm)', 'φ 5/8" (15.88 mm)', 'φ 3/4" (19.05 mm)', 'φ 7/8" (22.23 mm)', 'φ 1" (25.40 mm)']

        tk.Label(self.cnt_centrado_calc_punta, text="Dimensiones de Diseño - Punta", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(15, 5))

        f_dim_borde = tk.Frame(self.cnt_centrado_calc_punta, bg="#BDC3C7", bd=1, relief="solid")
        f_dim_borde.pack(pady=5, fill="x", padx=20)

        try:
            val_eb_m = float(self.datos_geo["eb"])
            hc_cm = val_eb_m * 100.0
            rz_cm = float(self.datos_armados["rz"])
            val_bp_m = float(self.datos_geo["bp"])
            lpun_cm = val_bp_m * 100.0
        except Exception as e:
            tk.Label(self.cnt_centrado_calc_punta, text=f"Complete primero geometría y parámetros de armados. ({e})",
                     fg="red", font=("Arial", 11), bg=COLOR_FONDO).pack(pady=20)
            return

        def crear_fila_dim(f_parent, r, sim, val, uni, desc):
            bg_c = "#FFFFFF" if r % 2 == 0 else "#F8F9FA"
            f_row = tk.Frame(f_parent, bg=bg_c)
            f_row.pack(fill="x", padx=1, pady=1)
            tk.Label(f_row, text=sim, font=("Arial", 9, "bold"), bg=bg_c, fg=COLOR_TEXTO, width=12, anchor="e").pack(side="left", padx=5, pady=4)
            if isinstance(val, tk.StringVar):
                e = tk.Entry(f_row, textvariable=val, font=("Arial", 9), justify="center", width=12, bd=1, relief="solid")
                e.pack(side="left", padx=5)
                e.bind("<KeyRelease>", lambda e: self.dibujar_tablas_calculo_punta())
            else:
                tk.Label(f_row, text=val, font=("Arial", 9, "bold"), fg="#2C3E50", bg=bg_c, width=12).pack(side="left", padx=5)
            tk.Label(f_row, text=uni, font=("Arial", 9, "bold"), bg=bg_c, fg="#2980B9", width=8).pack(side="left", padx=5)
            tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)

        crear_fila_dim(f_dim_borde, 0, "hC:", f"{hc_cm/100.0:.1f}", "m", "Altura de la cimentación")
        crear_fila_dim(f_dim_borde, 1, "rz:", f"{rz_cm:.1f}", "cm", "Recubrimiento de la zapata")
        crear_fila_dim(f_dim_borde, 2, "φfz:", "0.90", "-", "Factor de reducción para la cimentación")
        crear_fila_dim(f_dim_borde, 3, "lpun:", f"{lpun_cm:.0f}", "cm", "Longitud de la punta")

        self.frame_resultados_dinamicos_punta = tk.Frame(self.cnt_centrado_calc_punta, bg=COLOR_FONDO)
        self.frame_resultados_dinamicos_punta.pack(fill="both", expand=True)

        self.dibujar_tablas_calculo_punta()

    def dibujar_tablas_calculo_punta(self):
        for w in self.frame_resultados_dinamicos_punta.winfo_children():
            w.destroy()

        def crear_tabla_estetica(parent, filas):
            f_borde = tk.Frame(parent, bg="#BDC3C7", bd=1, relief="solid")
            f_borde.pack(pady=5, fill="x", padx=20)
            has_status = any(len(row) > 4 for row in filas)
            for i, row in enumerate(filas):
                sim, val, uni, desc = row[0], row[1], row[2], row[3]
                est = row[4] if len(row) > 4 else None
                bg_c = "#FFFFFF" if i % 2 == 0 else "#F8F9FA"
                f_row = tk.Frame(f_borde, bg=bg_c)
                f_row.pack(fill="x", padx=1, pady=1)
                tk.Label(f_row, text=sim, font=("Arial", 9, "bold"), bg=bg_c, fg="#2C3E50", anchor="e", width=15).pack(side="left", padx=5, pady=4)
                tk.Label(f_row, text=val, font=("Arial", 9, "bold"), fg="#2C3E50", bg=bg_c, width=15).pack(side="left", padx=5)
                tk.Label(f_row, text=uni, font=("Arial", 9), bg=bg_c, fg="#2980B9", width=8).pack(side="left", padx=5)
                if has_status:
                    if est is not None:
                        tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)
                        es_cumple = str(est).strip().lower() == "cumple"
                        c_bg = "#D5F5E3" if es_cumple else "#FADBD8"
                        c_fg = "#196F3D" if es_cumple else "#922B21"
                        tk.Label(f_row, text=est, font=("Arial", 9, "bold"), bg=c_bg, fg=c_fg, width=12, relief="solid", bd=1).pack(side="right", padx=10, pady=2)
                    else:
                        tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)
                else:
                    tk.Label(f_row, text=desc, font=("Arial", 9, "italic"), bg=bg_c, fg="#5D6D7E", anchor="w").pack(side="left", fill="x", expand=True, padx=5)

        def diametro_cm(texto, default):
            try:
                return self._diametro_varilla_cm(texto)
            except Exception:
                return default

        try:
            phi_f_cm = diametro_cm(self.var_p_punta.get(), 1.270)

            mu_f_kNm = float(self.datos_esfuerzos.get("mu_punta", 0.0))
            mu_f_kgfcm = mu_f_kNm * 10197.162
            mu_f_tm = mu_f_kNm * 0.1019716

            vu_f_kN = float(self.datos_esfuerzos.get("vu_punta", 0.0))
            vu_f_tm = vu_f_kN * 0.1019716

            fc = float(self.datos_armados.get("fc", 0.0))
            fy = float(self.datos_armados.get("fy", 0.0))
            rz = float(self.datos_armados.get("rz", 0.0))
            b = float(self.datos_armados.get("b_diseno", 0.0))
            phi_fz = 0.90
            phi_v = float(self.datos_armados.get("phi_v", 0.0))

            hc_cm = float(self.datos_geo.get("eb", 0.0)) * 100.0
            lpun_cm = float(self.datos_geo.get("bp", 0.0)) * 100.0

            asv_f = math.pi * (phi_f_cm ** 2) / 4.0
            zf = rz + (phi_f_cm / 2.0)
            df = hc_cm - zf

            a_val = 0.5
            b_coef = -2.0 * df
            denom_c = 0.85 * fc * b * phi_fz
            c_coef = (2.0 * mu_f_kgfcm) / denom_c if denom_c > 0 else 0.0

            discriminante = (b_coef ** 2) - (4 * a_val * c_coef)
            if discriminante >= 0:
                a1f = (-b_coef + math.sqrt(discriminante)) / (2 * a_val)
                a2f = (-b_coef - math.sqrt(discriminante)) / (2 * a_val)
            else:
                a1f, a2f = 0.0, 0.0

            af = a2f if (a2f > 0 and a2f < df) else a1f

            denom_as = phi_fz * fy * (df - af / 2.0)
            as_f = mu_f_kgfcm / denom_as if denom_as > 0 else 0.0
            as_f_cm = as_f / 100.0 if as_f > 0 else 0.0
            sc = (asv_f / as_f_cm) * 100.0 if as_f_cm > 0 else 0.0

            fr_f = 2.01 * math.sqrt(fc)
            sf_mod = b * (hc_cm ** 2) / 6.0
            mcr_f_tm = 1.1 * fr_f * sf_mod / 100000.0
            m_133_f = 1.33 * mu_f_tm
            estado_momento_min = "Cumple" if mu_f_tm >= min(mcr_f_tm, m_133_f) else "No Cumple"

            dv_f = df - af / 2.0
            estado_dv_f = "Cumple" if dv_f > max(0.9 * df, 0.72 * hc_cm) else "No Cumple"
            beta_f = 2.0 if lpun_cm < 3.0 * dv_f else 1.75

            vc_f_tm = 0.53 * beta_f * math.sqrt(fc) * b * dv_f / 1000.0
            vn1_f = vc_f_tm
            vn2_f = 0.25 * fc * b * dv_f / 1000.0
            vn_f_tm = min(vn1_f, vn2_f)
            vr_f_tm = phi_v * vn_f_tm
            estado_corte = "Cumple" if vu_f_tm < vr_f_tm else "No Cumple"

        except Exception as e:
            tk.Label(self.frame_resultados_dinamicos_punta, text=f"Faltan calcular esfuerzos previos... ({e})", fg="#7f8c8d", font=("Arial", 10, "italic"), bg=COLOR_FONDO).pack(pady=10)
            return

        f_cb_p = tk.Frame(self.frame_resultados_dinamicos_punta, bg=COLOR_FONDO)
        f_cb_p.pack(pady=(25, 5))
        tk.Label(f_cb_p, text="Acero por flexión", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        tk.Label(f_cb_p, text="  (φF:", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        cb_p = ttk.Combobox(f_cb_p, textvariable=self.var_p_punta, values=self.opciones_var, state="readonly", width=15, justify="center")
        cb_p.pack(side="left", padx=10)
        cb_p.bind("<<ComboboxSelected>>", lambda e: self.dibujar_tablas_calculo_punta())
        tk.Label(f_cb_p, text=")", font=("Arial", 11), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")

        f_flx = [
            ("Asv F =", f"{asv_f:.3f}", "cm²", "Área transversal de cada varilla"),
            ("z F =", f"{zf:.3f}", "cm", "Distancia de la fibra extrema al centroide"),
            ("d F =", f"{df:.3f}", "cm", "Peralte efectivo"),
            ("a F =", f"{af:.3f}", "cm", "Equilibrio Tracción Compresión"),
            ("As F =", f"{as_f_cm:.3f}", "cm²/m", "Cantidad de acero por m lineal"),
            ("s C =", f"{sc:.3f}", "cm", "Separación calculada φF"),
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_punta, f_flx)

        tk.Label(self.frame_resultados_dinamicos_punta, text="Acero mínimo", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_min = [
            ("fr F =", f"{fr_f:.3f}", "kgf/cm²", "Módulo de ruptura del concreto"),
            ("S F =", f"{sf_mod:.0f}", "cm³", "Módulo de sección"),
            ("Mcr F =", f"{mcr_f_tm:.3f}", "tonf·m", "Momento de agrietamiento"),
            ("1.33 Mu F =", f"{m_133_f:.3f}", "tonf·m", "Mayoración del momento último")
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_punta, f_min)

        f_res_flx = tk.Frame(self.frame_resultados_dinamicos_punta, bg="#EAF2F8", relief="solid", bd=1)
        f_res_flx.pack(pady=15, padx=20, fill="x")
        tk.Label(f_res_flx, text=f"φF = {phi_f_cm*10.0:.1f} mm  @  s C = {sc:.3f} cm", font=("Arial", 12, "bold"), bg="#EAF2F8", fg="#21618C").pack(pady=10)
        self.res_armado_punta = {
            "principal": self.var_p_punta.get(),
            "sep_principal": sc
        }

        tk.Label(self.frame_resultados_dinamicos_punta, text="Revisión por corte", font=("Arial", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(25, 5))
        f_cor = [
            ("Vu F =", f"{vu_f_tm:.2f}", "tonf", "Cortante actuante"),
            ("b =", f"{b:.0f}", "cm", "Ancho de diseño"),
            ("d C =", f"{df:.3f}", "cm", "Peralte efectivo"),
            ("dv F =", f"{dv_f:.3f}", "cm", "Peralte de corte efectivo", estado_dv_f)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_punta, f_cor)

        tk.Label(self.frame_resultados_dinamicos_punta, text="Cálculo de β", font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(15, 5))
        f_beta = [
            ("β F =", f"{beta_f:.2f}", "-", "Factor de cálculo"),
            ("Vc F =", f"{vc_f_tm:.3f}", "tonf", "Cortante resistente del concreto"),
            ("VN F =", f"{vn_f_tm:.3f}", "tonf", "Resistencia nominal a cortante"),
            ("VR F =", f"{vr_f_tm:.3f}", "tonf", "Resistencia real al cortante - Cimentación", estado_corte)
        ]
        crear_tabla_estetica(self.frame_resultados_dinamicos_punta, f_beta)

    def ir_a_resumen_armados(self):
        callback_armados = getattr(self, "_volver_pestana_anterior", None)
        if callback_armados and callback_armados != self.ir_a_resumen_armados:
            self._volver_armados_estructurales = callback_armados
        self._volver_pestana_anterior = self.ir_a_resumen_armados
        self.limpiar_contenedor()

        header = tk.Frame(self.contenedor, bg=COLOR_HEADER, height=80)
        header.pack(side="top", fill="x")
        tk.Label(header, text="MÓDULO DE ARMADOS ESTRUCTURALES", font=("Helvetica", 9, "bold"),
                 bg=COLOR_HEADER, fg=COLOR_ACCION).pack(pady=(15, 0))
        tk.Label(header, text="RESUMEN DE DISEÑO ARMADOS ESTRUCTURALES", font=("Helvetica", 16, "bold"),
                 bg=COLOR_HEADER, fg=COLOR_TEXT_H).pack(pady=(0, 15))

        bottom_bar = tk.Frame(self.contenedor, bg=COLOR_FONDO, height=50)
        bottom_bar.pack(side="bottom", fill="x", pady=10)
        btn_center = tk.Frame(bottom_bar, bg=COLOR_FONDO)
        btn_center.pack(expand=True)

        tk.Button(btn_center, text="< VOLVER A ARMADOS ESTRUCTURALES", command=self.volver_a_armados_estructurales,
                  bg="#7f8c8d", fg="white", font=("Arial", 10, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="GEOMETRÍA", command=lambda: self.ir_a_geometria_desde(self._volver_pestana_anterior),
                  bg="#34495E", fg="white", font=("Arial", 10, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="MENÚ PRINCIPAL", command=self.mostrar_menu_principal,
                  bg="#2c3e50", fg="white", font=("Arial", 10, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(btn_center, text="📄 GENERAR INFORME PDF", command=self.generar_informe_pdf,
                  bg="#8e44ad", fg="white", font=("Arial", 10, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=5).pack(side="left", padx=5)

        cuerpo = tk.Frame(self.contenedor, bg=COLOR_FONDO)
        cuerpo.pack(fill="both", expand=True, padx=30, pady=20)

        tk.Label(cuerpo, text="Resumen de armados", font=("Arial", 18, "bold"),
                 bg=COLOR_FONDO, fg=COLOR_ACCION).pack(pady=(5, 12))

        panel = tk.Frame(cuerpo, bg=COLOR_PANEL, relief="solid", bd=1)
        panel.pack(fill="both", expand=True, padx=20, pady=10)

        canvas = tk.Canvas(panel, bg="#FFFFFF", highlightthickness=0, height=520)
        canvas.pack(fill="both", expand=True, padx=15, pady=15)
        canvas.bind("<Configure>", lambda e, cv=canvas: self.redibujar_resumen_armados(cv))
        self.redibujar_resumen_armados(canvas)

    def volver_a_armados_estructurales(self):
        callback = getattr(self, "_volver_armados_estructurales", None)
        if callback:
            callback()
        else:
            self.ir_a_calculo_armados_pantalla()

    def _texto_armado_visual(self, titulo, datos):
        diam = datos.get("principal", "No definido")
        sep = datos.get("sep_principal", None)
        if "(" in diam and ")" in diam:
            diam = diam.split("(")[1].split(")")[0]
            diam = f"φ {diam}"
        if isinstance(sep, (int, float)):
            texto = f"{diam} @ {sep:.2f} cm"
        else:
            texto = f"{diam} @ -- cm"
        return f"{titulo}\n{texto}" if titulo else texto

    def _dibujar_caja_armado_resumen(self, canvas, x, y, titulo, datos, anchor="w"):
        color_azul = "#21618C"
        color_titulo = "#2C3E50"
        ancho = 275
        alto = 84
        if anchor == "e":
            x1, x2 = x - ancho, x
            tx = x2 - 16
            ancla = "e"
            justify = "right"
        else:
            x1, x2 = x, x + ancho
            tx = x1 + 16
            ancla = "w"
            justify = "left"
        y1, y2 = y - alto / 2, y + alto / 2
        canvas.create_rectangle(x1, y1, x2, y2, fill="#FFFFFF", outline="#D5DBDB", width=1)
        canvas.create_text(tx, y1 + 29, text=titulo, anchor=ancla, justify=justify,
                           font=("Arial", 11, "bold"), fill=color_titulo)
        canvas.create_text(tx, y1 + 58, text=self._texto_armado_visual("", datos), anchor=ancla, justify=justify,
                           font=("Arial", 11, "bold"), fill=color_azul)

    def redibujar_resumen_armados(self, canvas):
        canvas.delete("all")
        w = canvas.winfo_width() if canvas.winfo_width() > 1 else 1000
        h = canvas.winfo_height() if canvas.winfo_height() > 1 else 520

        perfil, ancho_total, alto_total = self._obtener_perfil_muro_esquematico()
        if not perfil or ancho_total <= 0 or alto_total <= 0:
            canvas.create_text(w / 2, h / 2, text="Complete la geometría para generar el resumen.",
                               font=("Arial", 12, "bold"), fill="#C0392B")
            return

        margen_x = 140
        margen_y = 70
        escala = min((w - 2 * margen_x) / ancho_total, (h - 2 * margen_y) / alto_total)
        escala = max(25, min(escala, 85))
        ox = (w - ancho_total * escala) / 2
        oy = h - 80

        base_pts = [(ox + x * escala, oy - y * escala) for x, y in perfil["base"]]
        tallo_pts = [(ox + x * escala, oy - y * escala) for x, y in perfil["tallo"]]

        canvas.create_line(ox - 55, oy, ox + ancho_total * escala + 55, oy, fill="#A67C52", width=3)
        canvas.create_polygon(base_pts, fill="#BDC3C7", outline="#2C3E50", width=2)
        canvas.create_polygon(tallo_pts, fill="#D5DBDB", outline="#2C3E50", width=2)

        refs = perfil["referencias"]
        azul = "#21618C"

        pantalla = getattr(self, "res_armado_pantalla", {})
        talon = getattr(self, "res_armado_talon", {})
        punta = getattr(self, "res_armado_punta", {})

        x_pan = ox + refs["x_pantalla_frente"] * escala
        y_pan = oy - (refs["y_base_superior"] + refs["altura_pantalla"] * 0.55) * escala
        x_tal = ox + ((refs["x_talon_inicio"] + refs["x_talon_fin"]) / 2) * escala
        y_tal = oy - refs["y_base_superior"] * escala + 12
        x_pun = ox + (refs["x_punta_fin"] / 2) * escala
        y_pun = oy - refs["y_base_superior"] * escala + 12

        canvas.create_oval(x_pan - 4, y_pan - 4, x_pan + 4, y_pan + 4, fill=azul, outline=azul)
        canvas.create_line(x_pan, y_pan, x_pan - 125, y_pan - 38, fill=azul, width=2, arrow=tk.LAST)
        self._dibujar_caja_armado_resumen(canvas, x_pan - 135, y_pan - 55, "Pantalla", pantalla, "e")

        canvas.create_oval(x_tal - 4, y_tal - 4, x_tal + 4, y_tal + 4, fill=azul, outline=azul)
        canvas.create_line(x_tal, y_tal, x_tal + 125, y_tal - 82, fill=azul, width=2, arrow=tk.LAST)
        self._dibujar_caja_armado_resumen(canvas, x_tal + 135, y_tal - 95, "Talón", talon, "w")

        canvas.create_oval(x_pun - 4, y_pun - 4, x_pun + 4, y_pun + 4, fill=azul, outline=azul)
        canvas.create_line(x_pun, y_pun, x_pun - 125, y_pun + 82, fill=azul, width=2, arrow=tk.LAST)
        self._dibujar_caja_armado_resumen(canvas, x_pun - 135, y_pun + 95, "Punta", punta, "e")

    def generar_informe_pdf(self):
        if not hasattr(self, 'res_fuerzas') or not self.res_fuerzas:
            messagebox.showwarning("Faltan datos", "Debe calcular las fuerzas y la estabilidad primero.")
            return

        self._actualizar_heq_automatico()

        es_gavion = "Gavion" in self.tipo_muro_actual
        if es_gavion and (not hasattr(self, "res_fuerzas_gaviones") or len(self.res_fuerzas_gaviones) == 0):
            messagebox.showwarning("Error", "Faltan datos de las filas del gavion.")
            return

        if es_gavion:
            try:
                self.res_fuerzas_gaviones, self.res_fuerzas = self._calcular_fuerzas_gaviones_estaticas()
                self._actualizar_sismo_gaviones_en_resultados()
            except Exception as e:
                messagebox.showwarning("Error", f"No se pudo actualizar el informe de gaviones:\n{e}")
                return

        rf_global = self.res_fuerzas

        if "MPAE" not in rf_global or "FPAE" not in rf_global:
            messagebox.showwarning("Datos Incompletos",
                                   "Debe ingresar a la pestana 'Revision Sismica' para que el programa calcule los empujes dinamicos antes de generar el informe.")
            return

        archivo = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("Archivo PDF", "*.pdf")],
                                               title="Guardar Memoria de Calculo")
        if not archivo: return

        try:
            try:
                import matplotlib.pyplot as plt
                plt.close('all')
            except Exception:
                pass
            archivos_temporales_pdf = []

            class MiPDF(FPDF):
                def _limpiar_texto_pdf(self, texto):
                    texto = str(texto)
                    texto = texto.replace("📄", "")
                    if getattr(self, "permitir_unicode", False):
                        return texto
                    reemplazos = {
                        "φ": "phi", "ϕ": "phi", "ρ": "rho", "γ": "gamma", "β": "beta",
                        "α": "alpha", "σ": "sigma", "ε": "eps", "≥": ">=", "≤": "<=",
                    }
                    for origen, destino in reemplazos.items():
                        texto = texto.replace(origen, destino)
                    return texto.encode("latin-1", "replace").decode("latin-1")

                def cell(self, w=None, h=None, txt='', border=0, ln=0, align='', fill=False, link='', **kwargs):
                    if "text" in kwargs:
                        kwargs["text"] = self._limpiar_texto_pdf(kwargs["text"])
                        return super().cell(w=w, h=h, border=border, align=align, fill=fill, link=link, **kwargs)
                    return super().cell(w, h, self._limpiar_texto_pdf(txt), border, ln, align, fill, link)

                def multi_cell(self, w, h=None, txt='', border=0, align='J', fill=False, **kwargs):
                    if "text" in kwargs:
                        kwargs["text"] = self._limpiar_texto_pdf(kwargs["text"])
                        return super().multi_cell(w=w, h=h, border=border, align=align, fill=fill, **kwargs)
                    return super().multi_cell(w, h, self._limpiar_texto_pdf(txt), border, align, fill, **kwargs)

                def header(self):
                    self.set_draw_color(44, 62, 80)
                    self.set_line_width(0.5)
                    self.rect(10, 10, 190, 277)

            pdf = MiPDF()
            pdf.permitir_unicode = False
            try:
                fuentes = {
                    "": r"C:\Windows\Fonts\arial.ttf",
                    "B": r"C:\Windows\Fonts\arialbd.ttf",
                    "I": r"C:\Windows\Fonts\ariali.ttf"
                }
                if all(os.path.exists(ruta) for ruta in fuentes.values()):
                    for estilo, ruta in fuentes.items():
                        pdf.add_font("Arial", estilo, ruta)
                    pdf.permitir_unicode = True
            except Exception:
                pdf.permitir_unicode = False
            pdf.set_margins(15, 15, 15)
            pdf.set_auto_page_break(auto=True, margin=15)

            nombres_limpios = {
                "H": "Altura Pantalla / Total (H)", "B": "Base Total (B)", "B_total": "Base Total Gavion (B)",
                "b_g": "Ancho Dado (bg)", "h_g": "Alto Dado (hg)", "n_gi": "Dados Izquierdos (ngi)",
                "n_gc": "Dados Centrales (ngc)", "n_gd": "Dados Derechos (ngd)", "h_gi": "Desnivel Izq. (hgi)",
                "h_gd": "Desnivel Der. (hgd)", "alpha": "Inclinacion Relleno (alpha)", "be": "Espolon (be)",
                "b1": "Base Pantalla Frontal (b1)", "ec": "Corona (ec)", "bp": "Punta (bp)", "eb": "Espesor Base (eb)",
                "bt": "Talon (bt)", "rho_muro": "Densidad del Muro (rho)", "rho_f": "Densidad Fundacion (rho_f)",
                "phi_f": "Angulo Friccion Fundacion (phi_f)", "c_f": "Cohesion Fundacion (c_f)",
                "rho_e": "Densidad Relleno (rho_e)",
                "phi_e": "Angulo Friccion Relleno (phi_e)", "c_e": "Cohesion Relleno (c_e)",
                "heq": "Altura Eq. Carga Viva (heq)",
                "qu": "Capacidad Portante Admisible (qu)", "phi_qu": "Factor de Reduccion (phi_qu)",
                "d_desplante": "Prof. Desplante (D)", "ug": "Coeficiente Friccion Gavion-Gavion (ug)",
                "z": "Aceleracion Roca (z) [g]", "Fa": "Factor Amplificacion (Fa)",
                "Rsismo": "Factor Reduccion Sismica (R)",
                "ka": "Coeficiente Activo (Ka)", "kp": "Coeficiente Pasivo (Kp)",
                "kpf": "Coeficiente Pasivo Fund. (Kpf)", "mu": "Coeficiente Friccion (mu)"
            }

            def titulo_seccion(texto):
                pdf.set_font("Arial", 'B', 12)
                pdf.set_text_color(41, 128, 185)
                pdf.cell(0, 8, texto.upper(), ln=True, align='L')
                pdf.set_text_color(0, 0, 0)
                pdf.ln(1)

            def crear_tabla(titulo, cabeceras, datos, anchos, alinea='C'):
                if titulo:
                    pdf.set_font("Arial", 'B', 11)
                    pdf.set_text_color(44, 62, 80)
                    pdf.cell(0, 6, titulo, ln=True, align='C')
                    pdf.set_text_color(0, 0, 0)
                pdf.set_font("Arial", 'B', 9)
                pdf.set_fill_color(220, 226, 230)
                for i, h in enumerate(cabeceras):
                    pdf.cell(anchos[i], 5, h, border=1, fill=True, align='C')
                pdf.ln()
                pdf.set_font("Arial", '', 9)
                for row in datos:
                    for i, val in enumerate(row):
                        v_str = str(val)
                        pdf.set_font("Arial", 'B' if v_str in ["Cumple", "No Cumple"] else '', 9)
                        if v_str == "Cumple":
                            pdf.set_fill_color(169, 223, 191)
                        elif v_str == "No Cumple":
                            pdf.set_fill_color(245, 183, 177)
                        elif "desestabilizante" in v_str.lower():
                            pdf.set_fill_color(250, 219, 216)
                        elif "estabilizante" in v_str.lower():
                            pdf.set_fill_color(212, 239, 223)
                        else:
                            pdf.set_fill_color(255, 255, 255)
                        fill = True if v_str in ["Cumple", "No Cumple"] or "estabilizante" in v_str.lower() else False
                        ali = 'C' if i < len(row) - 1 else alinea
                        if v_str in ["Cumple", "No Cumple"]: ali = 'C'
                        pdf.cell(anchos[i], 5, v_str, border=1, align=ali, fill=fill)
                    pdf.ln()
                pdf.ln(2)

            def esquema_hq(modo="2d", rf_nivel=None):
                try:
                    import matplotlib.pyplot as plt
                    import matplotlib.patches as patches
                    import math
                    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

                    color_muro = '#B7C3C7'
                    color_suelo = '#C7A979'
                    color_linea = '#2C3E50'

                    if es_gavion:
                        vH = float(self.datos_geo["H"])
                        vbg = float(self.datos_geo["b_g"])
                        vhg = float(self.datos_geo["h_g"])
                        ngi = int(self.datos_geo["n_gi"])
                        ngc = int(self.datos_geo["n_gc"])
                        ngd = int(self.datos_geo["n_gd"])
                        cols = [max(vH - (ngi - i) * float(self.datos_geo["h_gi"]), vhg) for i in range(ngi)]
                        cols += [vH] * ngc
                        cols += [max(vH - (i + 1) * float(self.datos_geo["h_gd"]), vhg) for i in range(ngd)]
                        if rf_nivel is not None and not bool(rf_nivel.get("incluir_base", False)):
                            z_nivel = max(0.0, min(vH, float(rf_nivel.get("z_eval", vH))))
                            h_central = max(cols) if cols else vH
                            cols = [
                                max(0.0, min(z_nivel, h_col - (h_central - z_nivel)))
                                for h_col in cols
                            ]
                        B = len(cols) * vbg
                        L = float(self.datos_geo.get("L_muro", 1.0))
                        if modo == "3d":
                            fig = plt.figure(figsize=(6.2, 4.6), dpi=220)
                            ax = fig.add_subplot(111, projection='3d')
                            for c, h in enumerate(cols):
                                x0, x1 = c * vbg, (c + 1) * vbg
                                y0, y1 = 0, L
                                n_bloques = max(1, int(math.ceil(h / vhg)))
                                for j in range(n_bloques):
                                    z0 = j * vhg
                                    z1 = min(h, (j + 1) * vhg)
                                    if z1 <= z0:
                                        continue
                                    faces = [
                                        [(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],
                                        [(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],
                                        [(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],
                                        [(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],
                                        [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],
                                        [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)]
                                    ]
                                    ax.add_collection3d(Poly3DCollection(faces, facecolors=color_muro,
                                                                         edgecolors=color_linea, linewidths=0.45,
                                                                         alpha=0.9))
                            ax.set_xlim(0, max(B, 1)); ax.set_ylim(0, max(L, 1)); ax.set_zlim(0, max(vH, 1))
                            ax.set_box_aspect([max(B,1), max(L,1), max(vH,1)])
                            ax.view_init(elev=17, azim=-65)
                            ax.axis('off')
                        else:
                            fig, ax = plt.subplots(figsize=(4.2, 5.0), dpi=220)
                            for c, h in enumerate(cols):
                                n_bloques = max(1, int(math.ceil(h / vhg)))
                                for j in range(n_bloques):
                                    z0 = j * vhg
                                    z1 = min(h, (j + 1) * vhg)
                                    if z1 <= z0:
                                        continue
                                    ax.add_patch(patches.Rectangle((c * vbg, z0), vbg, z1 - z0, linewidth=0.9,
                                                                   edgecolor=color_linea, facecolor=color_muro))
                            ax.plot([-0.5, B + 0.5], [0, 0], color='#795548', linewidth=2)
                            ax.set_aspect('equal', 'box'); ax.axis('off')
                    else:
                        H = float(self.datos_geo["H"])
                        B = float(self.datos_geo["B"])
                        eb = float(self.datos_geo["eb"])
                        bp = float(self.datos_geo["bp"])
                        b1 = float(self.datos_geo["b1"])
                        ec = float(self.datos_geo["ec"])
                        be = float(self.datos_geo.get("be", 0.0))
                        bt = float(self.datos_geo.get("bt", max(B - bp - b1 - ec - be, 0.0)))
                        alpha = float(self.datos_geo.get("alpha", 0.0))
                        L = float(self.datos_geo.get("L_muro", 1.0))
                        x_back = bp + b1 + ec + (be if self.tipo_muro_actual == "Gravedad" else 0.0)
                        tallo = [(bp, eb), (bp + b1, eb + H), (bp + b1 + ec, eb + H), (x_back, eb)]
                        relleno = [(x_back, eb), (B, eb), (B, eb + H + max(bt, 0.0) * math.tan(math.radians(alpha))), (bp + b1 + ec, eb + H)]

                        if modo == "3d":
                            fig = plt.figure(figsize=(6.2, 4.6), dpi=220)
                            ax = fig.add_subplot(111, projection='3d')
                            def prism(poly2d, color):
                                front = [(x, 0, z) for x, z in poly2d]
                                back = [(x, L, z) for x, z in poly2d]
                                faces = [front, back]
                                for i in range(len(poly2d)):
                                    faces.append([front[i], front[(i+1)%len(poly2d)], back[(i+1)%len(poly2d)], back[i]])
                                ax.add_collection3d(Poly3DCollection(faces, facecolors=color, edgecolors=color_linea, linewidths=0.5, alpha=0.82))
                            prism([(0,0),(B,0),(B,eb),(0,eb)], color_muro)
                            prism(tallo, color_muro)
                            if bt > 0:
                                prism(relleno, color_suelo)
                            zmax = eb + H + max(bt, 0.0) * math.tan(math.radians(alpha))
                            ax.set_xlim(0, max(B,1)); ax.set_ylim(0, max(L,1)); ax.set_zlim(0, max(zmax,1))
                            ax.set_box_aspect([max(B,1), max(L,1), max(zmax,1)])
                            ax.view_init(elev=17, azim=-65)
                            ax.axis('off')
                        else:
                            fig, ax = plt.subplots(figsize=(4.2, 5.0), dpi=220)
                            ax.add_patch(patches.Rectangle((0, 0), B, eb, linewidth=1, edgecolor=color_linea, facecolor=color_muro))
                            ax.add_patch(patches.Polygon(tallo, linewidth=1, edgecolor=color_linea, facecolor=color_muro))
                            if bt > 0:
                                ax.add_patch(patches.Polygon(relleno, linewidth=1, edgecolor=color_linea, facecolor=color_suelo, alpha=0.85))
                            ax.plot([-0.4, B + 0.4], [0, 0], color='#795548', linewidth=2)
                            ax.set_aspect('equal', 'box'); ax.axis('off')

                    ruta = f"esquema_tesis_{modo}_{len(archivos_temporales_pdf)}.png"
                    fig.tight_layout()
                    fig.savefig(ruta, bbox_inches='tight', transparent=True)
                    plt.close(fig)
                    archivos_temporales_pdf.append(ruta)
                    return ruta
                except Exception:
                    return None

            def formulas_lrfd(comb, rf, Bv, c_f, mu, qA, eM, ug=None):
                v, e, p, d = [], [], [], []
                mu_deslizamiento = ug if ug is not None and not bool(rf.get("incluir_base", False)) else mu
                for c, dc, eh, ev, llh, llv, eqpae, eqpir in comb:
                    mu_val = rf.get("MEH", 0) * eh + rf.get("MLLH", 0) * llh + rf.get("MPAE", 0) * eqpae + rf.get(
                        "MPIR", 0) * eqpir
                    mr_val = rf.get("MDC", 0) * dc + rf.get("MEV", 0) * ev + rf.get("MPp", 0) * eh + rf.get("MLLV",
                                                                                                            0) * llv
                    fv = rf.get("FDC", 0) * dc + rf.get("FEV", 0) * ev + rf.get("FLLV", 0) * llv
                    fd = rf.get("FEH", 0) * eh + rf.get("FLLH", 0) * llh + rf.get("FPAE", 0) * eqpae + rf.get("FPIR",
                                                                                                              0) * eqpir

                    fs_v = mu_val / mr_val if mr_val > 0 else 999.9
                    v.append(
                        (c, f"{mu_val:.2f}", f"{mr_val:.2f}", f"{fs_v:.2f}", "Cumple" if fs_v <= 1.0 else "No Cumple"))

                    e_val = abs((Bv / 2) - ((mr_val - mu_val) / fv)) if fv > 0 else 0
                    fs_e = e_val / eM if eM > 0 else 999.9
                    e.append((c, f"{fv:.2f}", f"{e_val:.2f}", f"{fs_e:.2f}", "Cumple" if fs_e <= 1.0 else "No Cumple"))

                    sig_v = fv / (Bv - 2 * e_val) if (Bv - 2 * e_val) > 0 else 999.9
                    fs_p = sig_v / qA if qA > 0 else 999.9
                    p.append((c, f"{sig_v:.2f}", "-", f"{fs_p:.2f}", "Cumple" if fs_p <= 1.0 else "No Cumple"))

                    frt = rf.get("FPp", 0) * eh + (fv * mu_deslizamiento + Bv * c_f)
                    fs_d = fd / frt if frt > 0 else 999.9
                    d.append((c, f"{fd:.2f}", f"{frt:.2f}", f"{fs_d:.2f}", "Cumple" if fs_d <= 1.0 else "No Cumple"))
                return v, e, p, d

            def formulas_lrfd_portante(comb, rf, Bv, qA):
                suelo, roca_dentro, roca_fuera = [], [], []
                tipo_actual = ""
                if hasattr(self, "tipo_muro_var"):
                    tipo_actual = str(self.tipo_muro_var.get()).lower()
                usar_excentricidad_firmada = "gavion" in tipo_actual
                for c, dc, eh, ev, llh, llv, eqpae, eqpir in comb:
                    mu_val = rf.get("MEH", 0) * eh + rf.get("MLLH", 0) * llh + rf.get("MPAE", 0) * eqpae + rf.get(
                        "MPIR", 0) * eqpir
                    mr_val = rf.get("MDC", 0) * dc + rf.get("MEV", 0) * ev + rf.get("MPp", 0) * eh + rf.get("MLLV",
                                                                                                            0) * llv
                    fv = rf.get("FDC", 0) * dc + rf.get("FEV", 0) * ev + rf.get("FLLV", 0) * llv
                    e_calc = (Bv / 2) - ((mr_val - mu_val) / fv) if fv > 0 else 0.0
                    e_val = e_calc if usar_excentricidad_firmada else abs(e_calc)

                    den_suelo = Bv - (2.0 * e_val)
                    sig_suelo = fv / den_suelo if den_suelo > 0 else 999.9
                    dc_suelo = sig_suelo / qA if qA > 0 else 999.9
                    suelo.append((c, f"{sig_suelo:.2f}", "-", f"{dc_suelo:.2f}", "Cumple" if dc_suelo <= 1.0 else "No Cumple"))

                    sigma_prom = fv / Bv if Bv > 0 else 999.9
                    factor_e = (6.0 * e_val / Bv) if Bv > 0 else 0.0
                    sig_max_d = sigma_prom * (1.0 + factor_e) if Bv > 0 else 999.9
                    sig_min_d = sigma_prom * (1.0 - factor_e) if Bv > 0 else 999.9
                    dc_roca_d = sig_max_d / qA if qA > 0 else 999.9
                    roca_dentro.append((c, f"{sig_max_d:.2f}", f"{sig_min_d:.2f}", f"{dc_roca_d:.2f}",
                                        "Cumple" if dc_roca_d <= 1.0 else "No Cumple"))

                    den_roca_fuera = 3.0 * ((Bv / 2.0) - e_val)
                    sig_max_f = (2.0 * fv) / den_roca_fuera if den_roca_fuera > 0 else 999.9
                    dc_roca_f = sig_max_f / qA if qA > 0 else 999.9
                    roca_fuera.append((c, f"{sig_max_f:.2f}", "0.00", f"{dc_roca_f:.2f}",
                                       "Cumple" if dc_roca_f <= 1.0 else "No Cumple"))
                return suelo, roca_dentro, roca_fuera

            def tabla_resumen_fuerzas(datos):
                pdf.set_font("Arial", 'B', 11)
                pdf.set_text_color(41, 128, 185)
                pdf.cell(0, 6, "RESUMEN DE FUERZAS Y MOMENTOS", ln=True, align='C')
                pdf.set_text_color(0, 0, 0)
                for fila in datos:
                    sym, val, unit, desc, is_destab = fila
                    pdf.set_font("Arial", 'B', 9)
                    pdf.cell(20, 5, sym, border=1, align='C')
                    pdf.set_font("Arial", '', 9)
                    pdf.cell(25, 5, val, border=1, align='C')
                    pdf.cell(15, 5, unit, border=1, align='C')
                    pdf.set_fill_color(245, 183, 177) if is_destab else pdf.set_fill_color(169, 223, 191)
                    pdf.set_font("Arial", 'I', 9)
                    pdf.cell(110, 5, desc, border=1, fill=True, align='L')
                    pdf.ln()
                pdf.ln(2)

            def tabla_foto4_lrfd(titulo_general, combinaciones, tipo_revision):
                pdf.set_font("Arial", 'B', 11)
                pdf.set_text_color(44, 62, 80)
                pdf.cell(0, 6, titulo_general, ln=True, align='C')
                pdf.set_text_color(0, 0, 0)
                for comb_name, data_comb in combinaciones:
                    pdf.set_font("Arial", 'B', 9)
                    pdf.set_fill_color(189, 195, 199)
                    header_txt = "MU [kNm]" if tipo_revision == 1 else "Fv [kN]" if tipo_revision == 2 else "qv [kN/m2]" if tipo_revision == 3 else "Fd [kN]"
                    header_txt2 = "MR [kNm]" if tipo_revision == 1 else "e [m]" if tipo_revision == 2 else "-" if tipo_revision == 3 else "FRT [kN]"
                    headers = [comb_name, header_txt, header_txt2, "D/C", "ESTADO"]
                    ancho = 170 / 5
                    for h in headers: pdf.cell(ancho, 5, h, border=1, fill=True, align='C')
                    pdf.ln()
                    pdf.set_font("Arial", '', 9)
                    for row in data_comb:
                        caso, val1, val2, dc, est = row
                        pdf.cell(ancho, 5, str(caso), border=1, align='C')
                        pdf.cell(ancho, 5, f"{val1}", border=1, align='C')
                        pdf.cell(ancho, 5, f"{val2}", border=1, align='C')
                        pdf.cell(ancho, 5, f"{dc}", border=1, align='C')
                        pdf.set_font("Arial", 'B', 9)
                        if est == "Cumple":
                            pdf.set_fill_color(169, 223, 191);
                            pdf.set_text_color(25, 111, 61)
                        else:
                            pdf.set_fill_color(245, 183, 177);
                            pdf.set_text_color(148, 49, 38)
                        pdf.cell(ancho, 5, est, border=1, fill=True, align='C')
                        pdf.set_font("Arial", '', 9);
                        pdf.set_text_color(0, 0, 0);
                        pdf.ln()
                    pdf.ln(1)

            def tabla_portante_roca_lrfd(titulo_general, combinaciones):
                pdf.set_font("Arial", 'B', 11)
                pdf.set_text_color(44, 62, 80)
                pdf.cell(0, 6, titulo_general, ln=True, align='C')
                pdf.set_text_color(0, 0, 0)
                for comb_name, data_comb in combinaciones:
                    pdf.set_font("Arial", 'B', 9)
                    pdf.set_fill_color(189, 195, 199)
                    headers = [comb_name, "qv max [kN/m2]", "qv min [kN/m2]", "D/C", "ESTADO"]
                    ancho = 170 / 5
                    for h in headers:
                        pdf.cell(ancho, 5, h, border=1, fill=True, align='C')
                    pdf.ln()
                    pdf.set_font("Arial", '', 9)
                    for row in data_comb:
                        caso, val1, val2, dc, est = row
                        pdf.cell(ancho, 5, str(caso), border=1, align='C')
                        pdf.cell(ancho, 5, f"{val1}", border=1, align='C')
                        pdf.cell(ancho, 5, f"{val2}", border=1, align='C')
                        pdf.cell(ancho, 5, f"{dc}", border=1, align='C')
                        pdf.set_font("Arial", 'B', 9)
                        if est == "Cumple":
                            pdf.set_fill_color(169, 223, 191)
                            pdf.set_text_color(25, 111, 61)
                        else:
                            pdf.set_fill_color(245, 183, 177)
                            pdf.set_text_color(148, 49, 38)
                        pdf.cell(ancho, 5, est, border=1, fill=True, align='C')
                        pdf.set_font("Arial", '', 9)
                        pdf.set_text_color(0, 0, 0)
                        pdf.ln()
                    pdf.ln(1)

            pdf.add_page()
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(0, 8, "MEMORIA DE CALCULO", ln=True, align='C')
            pdf.set_font("Arial", 'B', 10)
            pdf.set_text_color(100, 100, 100)
            nombre_muro_pdf = "Pantalla" if self.tipo_muro_actual == "Voladizo" else self.tipo_muro_actual
            pdf.cell(0, 5, f"TIPO DE MURO: {nombre_muro_pdf.upper()}", ln=True, align='C')
            pdf.set_text_color(0, 0, 0)
            pdf.ln(3)

            unidades_geo = {
                "H": "m", "B": "m", "B_total": "m", "b_g": "m", "h_g": "m", "h_gi": "m", "h_gd": "m",
                "n_gi": "-", "n_gc": "-", "n_gd": "-", "alpha": "grados", "L_muro": "m", "be": "m", "b1": "m",
                "ec": "m", "bp": "m", "eb": "m", "bt": "m"
            }
            unidades_suelo = {
                "rho_muro": "kN/m3", "rho_f": "kN/m3", "phi_f": "grados", "c_f": "kN/m2",
                "rho_e": "kN/m3", "phi_e": "grados", "c_e": "kN/m2", "heq": "m", "qu": "kgf/cm2",
                "phi_qu": "-", "d_desplante": "m", "ug": "-"
            }
            unidades_sismo = {"z": "-", "Fa": "-", "Rsismo": "-"}
            unidades_coef = {"ka": "-", "kp": "-", "kpf": "-", "mu": "-"}

            titulo_seccion("1. Datos Geometricos")
            d_geo = [[nombres_limpios.get(k, k), f"{float(v):.3f}" if str(v).replace('.', '', 1).replace('-', '', 1).isdigit() else str(v), unidades_geo.get(k, "-")] for k, v in self.datos_geo.items()]
            crear_tabla("", ["Parametro", "Valor", "Unidad"], d_geo, [90, 40, 40])

            titulo_seccion("2. Parametros Tecnicos")
            keys_suelo = ["rho_muro", "rho_f", "phi_f", "c_f", "rho_e", "phi_e", "c_e", "heq", "qu", "phi_qu", "d_desplante", "ug"]
            d_sue = [[nombres_limpios.get(k, k), str(self.datos_suelo.get(k, "0")), unidades_suelo.get(k, "-")] for k in keys_suelo if k in self.datos_suelo]
            crear_tabla("", ["Parametro Tecnico", "Valor", "Unidad"], d_sue, [90, 40, 40])

            titulo_seccion("3. Parametros del Sismo")
            keys_sis = ["z", "Fa", "Rsismo"]
            d_sis = [[nombres_limpios.get(k, k), str(self.datos_suelo.get(k, "0")), unidades_sismo.get(k, "-")] for k in keys_sis if k in self.datos_suelo]
            crear_tabla("", ["Parametro Sismico", "Valor", "Unidad"], d_sis, [90, 40, 40])

            titulo_seccion("4. Coeficientes Calculados")
            if "mu" not in self.datos_suelo:
                if "u" in self.datos_suelo:
                    self.datos_suelo["mu"] = self.datos_suelo["u"]
                else:
                    self.datos_suelo["mu"] = f"{math.tan((2 / 3) * math.radians(float(self.datos_suelo.get('phi_f', 0)))):.4f}"
            keys_coef = ["ka", "kp", "kpf", "mu"]
            d_coef = [[nombres_limpios.get(k, k), str(self.datos_suelo.get(k, "0")), unidades_coef.get(k, "-")] for k in keys_coef if k in self.datos_suelo]
            crear_tabla("", ["Coeficiente Calculado", "Valor", "Unidad"], d_coef, [90, 40, 40])

            if not es_gavion:
                pdf.add_page()
                titulo_seccion("5. Esquema Gráfico del Muro (3D y 2D)")
                ruta_3d = esquema_hq("3d")
                if ruta_3d:
                    y_3d = pdf.get_y() + 2
                    pdf.image(ruta_3d, x=45, y=y_3d, w=120)
                    pdf.set_y(y_3d + 108)
                ruta_2d = esquema_hq("2d")
                if ruta_2d:
                    if pdf.get_y() + 88 > 272:
                        pdf.add_page()
                        titulo_seccion("5. Esquema Gráfico del Muro (3D y 2D)")
                    y_2d = pdf.get_y() + 10
                    pdf.image(ruta_2d, x=72, y=y_2d, w=66)
                    pdf.set_y(y_2d + 86)

            ajuste_num_pdf = 1 if es_gavion else 0

            def titulo_num_pdf(numero, texto):
                titulo_seccion(f"{numero - ajuste_num_pdf}. {texto}")

            s1 = [("S", 1, 1, 1, 1, 1, 0, 0), ("1", 0.9, 1.5, 1, 1.75, 1.75, 0, 0),
                  ("2", 1.25, 1.5, 1, 1.75, 1.75, 0, 0), ("3", 0.9, 1.5, 1.35, 1.75, 1.75, 0, 0),
                  ("4", 0.9, 1, 1.35, 1.75, 1.75, 0, 0), ("5", 1.25, 1.5, 1.35, 1.75, 1.75, 0, 0),
                  ("6", 1.25, 1.0, 1.35, 1.75, 0.0, 0, 0), ("7", 1.25, 1.5, 1.0, 1.75, 0.0, 0, 0)]

            s2 = [("S", 1, 1, 1, 1, 1, 0, 0), ("1", 0.9, 1.5, 1, 1.35, 1.35, 0, 0),
                  ("2", 1.25, 1.5, 1, 1.35, 1.35, 0, 0), ("3", 0.9, 1.5, 1.35, 1.35, 1.35, 0, 0),
                  ("4", 0.9, 1, 1.35, 1.35, 1.35, 0, 0), ("5", 1.25, 1.5, 1.35, 1.35, 1.35, 0, 0),
                  ("6", 1.25, 1.0, 1.35, 1.35, 0.0, 0, 0), ("7", 1.25, 1.5, 1.0, 1.35, 0.0, 0, 0)]

            ex = [("1", 1, 1, 1, 0, 0, 0.5, 1), ("2", 1, 1, 1, 0, 0, 1, 0.5), ("3", 1, 1, 1, 1, 0, 0.5, 1),
                  ("4", 1, 1, 1, 1, 0, 1, 0.5), ("5", 1, 1, 1, 1, 1, 0.5, 1), ("6", 1, 1, 1, 1, 1, 1, 0.5)]

            qADM = float(self.datos_suelo.get("qu", 0.0)) * 9.81 * 10.0 * float(self.datos_suelo.get("phi_qu", 1.0))
            k1k2 = 2.0 / 3.0
            phi_e = float(self.datos_suelo.get("phi_e", 0.0))
            c_f = float(self.datos_suelo.get("c_f", 0.0))
            mu = float(self.datos_suelo.get("mu", self.datos_suelo.get("u", 0.0)))
            ug = float(self.datos_suelo.get("ug", 0.80)) if es_gavion else None

            niveles_a_evaluar = [self.res_fuerzas] + self.res_fuerzas_gaviones if es_gavion else [
                {"Nivel": "Base Global", **self.res_fuerzas}]

            for rf in niveles_a_evaluar:
                pdf.add_page()
                if es_gavion:
                    pdf.set_font("Arial", 'B', 14);
                    pdf.set_fill_color(52, 73, 94);
                    pdf.set_text_color(255, 255, 255)
                    pdf.cell(0, 10, f" --- ANALISIS DEL NIVEL: {rf['Nivel'].upper()} --- ", ln=True, align='C',
                             fill=True)
                    pdf.set_text_color(0, 0, 0);
                    pdf.ln(5)
                    pdf.set_font("Arial", 'B', 11)
                    pdf.set_text_color(41, 128, 185)
                    pdf.cell(0, 6, "ESQUEMA DEL NIVEL ANALIZADO (3D Y 2D)", ln=True, align='C')
                    pdf.set_text_color(0, 0, 0)
                    y_esq = pdf.get_y() + 2
                    ruta_nivel_3d = esquema_hq("3d", rf)
                    ruta_nivel_2d = esquema_hq("2d", rf)
                    if ruta_nivel_3d:
                        pdf.image(ruta_nivel_3d, x=24, y=y_esq, w=78)
                    if ruta_nivel_2d:
                        pdf.image(ruta_nivel_2d, x=126, y=y_esq + 2, w=48)
                    if ruta_nivel_3d or ruta_nivel_2d:
                        pdf.set_y(y_esq + 70)

                Bv, eM = rf.get("Bval", 1), rf.get("Bval", 1) / 6.0
                fdc, mdc, fev, mev = rf.get("FDC", 0), rf.get("MDC", 0), rf.get("FEV", 0), rf.get("MEV", 0)
                feh, meh, fllh, mllh = rf.get("FEH", 0), rf.get("MEH", 0), rf.get("FLLH", 0), rf.get("MLLH", 0)
                fllv, mllv, fpp, mpp = rf.get("FLLV", 0), rf.get("MLLV", 0), rf.get("FPp", 0), rf.get("MPp", 0)
                fpae, mpae, fpir, mpir = rf.get("FPAE", 0), rf.get("MPAE", 0), rf.get("FPIR", 0), rf.get("MPIR", 0)

                titulo_num_pdf(6, "Fuerzas Estabilizantes y Desestabilizantes")
                if es_gavion:
                    d_des = [("Empuje Tierra (Horiz.)", f"{feh:.2f}", f"{meh:.2f}", "Componente horizontal activa"),
                             ("Carga Viva (Horiz.)", f"{fllh:.2f}", f"{mllh:.2f}", "Empuje inducido por carga viva")]
                    crear_tabla("FUERZAS DESESTABILIZANTES",
                                ["Fuerza", "Magnitud [kN]", "Momento [kNm]", "Descripcion"], d_des, [50, 30, 30, 60],
                                'L')
                    d_est = [("Peso Muro", f"{fdc:.2f}", f"{mdc:.2f}", "Carga muerta del muro"),
                             ("Suelo Estabilizante", f"{fev:.2f}", f"{mev:.2f}", "Peso del suelo sobre talon/dados"),
                             ("Carga Viva Vert.", f"{fllv:.2f}", f"{mllv:.2f}", "Carga viva vertical"),
                             ("Desplante Terreno", f"{fpp:.2f}", f"{mpp:.2f}", "Empuje pasivo en la punta")]
                    crear_tabla("FUERZAS ESTABILIZANTES", ["Fuerza", "Magnitud [kN]", "Momento [kNm]", "Descripcion"],
                                d_est, [50, 30, 30, 60], 'L')

                elif self.tipo_muro_actual == "Gravedad" or self.tipo_muro_actual == "Voladizo":
                    H = float(self.datos_geo["H"])
                    B = float(self.datos_geo["B"])
                    eb = float(self.datos_geo["eb"])
                    bp = float(self.datos_geo["bp"])
                    b1 = float(self.datos_geo["b1"])
                    ec = float(self.datos_geo["ec"])
                    bt = float(self.datos_geo["bt"])
                    be = float(self.datos_geo["be"])
                    alpha_deg = float(self.datos_geo["alpha"])
                    D = float(self.datos_suelo["d_desplante"])

                    rho_muro = float(self.datos_suelo["rho_muro"])
                    rho_e = float(self.datos_suelo["rho_e"])
                    rho_f = float(self.datos_suelo["rho_f"])

                    datos_des = [
                        ("Empuje Tierra (Horiz.)", f"{feh:.2f}", "-", f"{meh:.2f}"),
                        ("Carga Viva (Horiz.)", f"{fllh:.2f}", "-", f"{mllh:.2f}"),
                        ("TOTAL DESESTABILIZANTE", f"{feh + fllh:.2f}", "-", f"{meh + mllh:.2f}")
                    ]
                    crear_tabla("FUERZAS DESESTABILIZANTES", ["Fuerza", "Magnitud [kN]", "Brazo [m]", "Momento [kNm]"],
                                datos_des, [50, 30, 30, 60], 'C')

                    datos_dc = []
                    sum_f_m, sum_m_m = 0, 0
                    rows_m_data = [("1 (Base)", B * eb, B / 2),
                                   ("2 (Pant. Frontal)", 0.5 * b1 * H, bp + b1 * 2 / 3),
                                   ("3 (Pant. Central)", ec * H, bp + b1 + ec / 2),
                                   ("4 (Espuelon)", 0.5 * be * H, bp + b1 + ec + be / 3)]
                    for n, a, br in rows_m_data:
                        if a > 0:
                            f = a * rho_muro
                            m = f * br
                            sum_f_m += f
                            sum_m_m += m
                            datos_dc.append([n, f"{a:.2f}", f"{f:.2f}", f"{br:.2f}", f"{m:.2f}"])

                    if datos_dc:
                        datos_dc.append(["TOTAL MURO", "-", f"{sum_f_m:.2f}", "-", f"{sum_m_m:.2f}"])
                        crear_tabla("PESO PROPIO DEL MURO (ESTABILIZANTE)",
                                    ["Elemento", "Area [m2]", "Fuerza [kN]", "Brazo [m]", "Momento [kNm]"], datos_dc,
                                    [40, 30, 35, 30, 35], 'C')

                    datos_ev = []
                    sum_f_s, sum_m_s = 0, 0
                    area_inc = 0.5 * bt * (bt * math.tan(math.radians(alpha_deg))) if alpha_deg > 0 else 0.0
                    area_punta = bp * max(0.0, D - eb)
                    rows_s_data = [("1 (Talon)", bt * H, rho_e, B - bt / 2),
                                   ("2 (Espuelon)", 0.5 * be * H, rho_e, bp + b1 + ec + be * 2 / 3),
                                   ("3 (Relleno inc.)", area_inc, rho_e, B - bt / 3),
                                   ("4 (Punta)", area_punta, rho_f, bp / 2)]
                    for n, a, rho_val, br in rows_s_data:
                        if a > 0:
                            f = a * rho_val
                            m = f * br
                            sum_f_s += f
                            sum_m_s += m
                            datos_ev.append([n, f"{a:.2f}", f"{f:.2f}", f"{br:.2f}", f"{m:.2f}"])

                    if datos_ev:
                        datos_ev.append(["TOTAL SUELO", "-", f"{sum_f_s:.2f}", "-", f"{sum_m_s:.2f}"])
                        crear_tabla("PESO DEL SUELO (ESTABILIZANTE)",
                                    ["Elemento", "Area [m2]", "Fuerza [kN]", "Brazo [m]", "Momento [kNm]"], datos_ev,
                                    [40, 30, 35, 30, 35], 'C')

                    datos_otros_est = []
                    if fllv > 0:
                        datos_otros_est.append(["Carga Viva Vert.", "-", f"{fllv:.2f}", "-", f"{mllv:.2f}"])
                    if fpp > 0:
                        datos_otros_est.append(["Desplante Terreno", "-", f"{fpp:.2f}", "-", f"{mpp:.2f}"])

                    if datos_otros_est:
                        crear_tabla("OTRAS FUERZAS ESTABILIZANTES",
                                    ["Fuerza", "Area [m2]", "Magnitud [kN]", "Brazo [m]", "Momento [kNm]"],
                                    datos_otros_est, [40, 30, 35, 30, 35], 'C')

                res_f = [("FEH", f"{feh:.2f}", "kN", "{Desestabilizante empuje tierra}", True),
                         ("MEH", f"{meh:.2f}", "kNm", "{Desestabilizante empuje tierra}", True),
                         ("FLLH", f"{fllh:.2f}", "kN", "{Desestabilizante carga viva}", True),
                         ("MLLH", f"{mllh:.2f}", "kNm", "{Desestabilizante carga viva}", True),
                         ("FDC", f"{fdc:.2f}", "kN", "{Estabilizante carga muerta}", False),
                         ("MDC", f"{mdc:.2f}", "kNm", "{Estabilizante carga muerta}", False),
                         ("FEV", f"{fev:.2f}", "kN", "{Estabilizante tierra}", False),
                         ("MEV", f"{mev:.2f}", "kNm", "{Estabilizante tierra}", False),
                         ("FLLV", f"{fllv:.2f}", "kN", "{Estabilizante vertical carga viva}", False),
                         ("MLLV", f"{mllv:.2f}", "kNm", "{Estabilizante vertical carga viva}", False),
                         ("FPp", f"{fpp:.2f}", "kN", "{Estabilizante desplante}", False),
                         ("MPp", f"{mpp:.2f}", "kNm", "{Estabilizante desplante}", False)]
                tabla_resumen_fuerzas(res_f)

                pdf.add_page()
                titulo_num_pdf(7, "Condiciones de Estabilidad Estatica (ASD)")
                MU = meh + mllh
                MR1 = mdc + mev + mpp
                MR2 = MR1 + mllv

                DCV1 = MR1 / MU if MU > 0 else 999.99
                DCV2 = MR2 / MU if MU > 0 else 999.99
                est_v1 = "Cumple" if DCV1 >= 3.0 else "No Cumple"
                est_v2 = "Cumple" if DCV2 >= 3.0 else "No Cumple"

                eMAX = Bv / 6.0
                FV = fdc + fev
                FV2 = FV + fllv

                e1 = abs((Bv / 2.0) - ((MR1 - MU) / FV)) if FV > 0 else 999.99
                if es_gavion:
                    e2 = abs((Bv / 2.0) - ((MR2 - MU) / FV2)) if FV2 > 0 else 999.99
                else:
                    e2 = abs((Bv / 2.0) - ((MR2 - MU) / FV)) if FV > 0 else 999.99

                DCE1 = e1 / eMAX if eMAX > 0 else 999.99
                DCE2 = e2 / eMAX if eMAX > 0 else 999.99
                est_e1 = "Cumple" if DCE1 <= 1.0 else "No Cumple"
                est_e2 = "Cumple" if DCE2 <= 1.0 else "No Cumple"

                if es_gavion:
                    qp1 = (FV / Bv) * (1 - 6 * e1 / Bv) if Bv > 0 else 999.99
                    qt1 = (FV / Bv) * (1 + 6 * e1 / Bv) if Bv > 0 else 999.99
                    qp2 = (FV2 / Bv) * (1 - 6 * e2 / Bv) if Bv > 0 else 999.99
                    qt2 = (FV2 / Bv) * (1 + 6 * e2 / Bv) if Bv > 0 else 999.99
                else:
                    qp1 = (FV / Bv) * (1 + 6 * e1 / Bv) if Bv > 0 else 999.99
                    qt1 = (FV / Bv) * (1 - 6 * e1 / Bv) if Bv > 0 else 999.99
                    qp2 = (FV / Bv) * (1 + 6 * e2 / Bv) if Bv > 0 else 999.99
                    qt2 = (FV / Bv) * (1 - 6 * e2 / Bv) if Bv > 0 else 999.99

                DCP1 = qADM / qp1 if qp1 > 0 else 0
                DCP2 = qADM / qp2 if qp2 > 0 else 0

                est_p1 = "Cumple" if DCP1 >= 3.0 else "No Cumple"
                est_p2 = "Cumple" if DCP2 >= 3.0 else "No Cumple"

                FU = feh + fllh
                coef_desl_asd = ug if es_gavion and not bool(rf.get("incluir_base", False)) else math.tan(math.radians(k1k2 * phi_e))
                FR1_desl = (fdc + fev) * coef_desl_asd + Bv * k1k2 * c_f + fpp
                FR2_desl = (fdc + fev + fllv) * coef_desl_asd + Bv * k1k2 * c_f + fpp

                DCH1 = FR1_desl / FU if FU > 0 else 999.99
                DCH2 = FR2_desl / FU if FU > 0 else 999.99
                est_h1 = "Cumple" if DCH1 >= 1.6 else "No Cumple"
                est_h2 = "Cumple" if DCH2 >= 1.6 else "No Cumple"

                datos_volteo_pdf = [
                    ("MU:", f"{MU:.4f}", "kNm", "Momento desestab. total", "-"),
                    ("MR1:", f"{MR1:.4f}", "kNm", "Momento estabilizante Caso 1", "-"),
                    ("MR2:", f"{MR2:.4f}", "kNm", "Momento estabilizante Caso 2", "-"),
                    ("D/C V1:", f"{DCV1:.4f}", "-", "Ratio D/C Caso 1", est_v1),
                    ("D/C V2:", f"{DCV2:.4f}", "-", "Ratio D/C Caso 2", est_v2),
                    ("FS:", "3.00", "-", "Factor de seguridad ESTATICO", "-")
                ]
                crear_tabla("VOLTEO - ASD", ["Param.", "Valor", "Unid.", "Desc.", "Estado"], datos_volteo_pdf,
                            [20, 25, 15, 80, 30], 'L')

                if es_gavion:
                    datos_exc_pdf = [
                        ("eMAX:", f"{eMAX:.4f}", "m", "Excentricidad permitida B/6", "-"),
                        ("Fv1:", f"{FV:.4f}", "kN", "Fuerza vertical Caso 1", "-"),
                        ("Fv2:", f"{FV2:.4f}", "kN", "Fuerza vertical Caso 2", "-"),
                        ("e1:", f"{e1:.4f}", "m", "Excentricidad Caso 1", "-"),
                        ("e2:", f"{e2:.4f}", "m", "Excentricidad Caso 2", "-"),
                        ("D/C E1:", f"{DCE1:.4f}", "-", "Ratio D/C Caso 1", est_e1),
                        ("D/C E2:", f"{DCE2:.4f}", "-", "Ratio D/C Caso 2", est_e2),
                        ("FS:", "0.167", "-", "Factor de seguridad ESTATICO", "-")
                    ]
                else:
                    datos_exc_pdf = [
                        ("eMAX:", f"{eMAX:.4f}", "m", "Excentricidad permitida B/6", "-"),
                        ("Fv:", f"{FV:.4f}", "kN", "Fuerza vertical total", "-"),
                        ("e1:", f"{e1:.4f}", "m", "Excentricidad Caso 1", "-"),
                        ("e2:", f"{e2:.4f}", "m", "Excentricidad Caso 2", "-"),
                        ("D/C E1:", f"{DCE1:.4f}", "-", "Ratio D/C Caso 1", est_e1),
                        ("D/C E2:", f"{DCE2:.4f}", "-", "Ratio D/C Caso 2", est_e2),
                        ("FS:", "0.167", "-", "Factor de seguridad ESTATICO", "-")
                    ]
                crear_tabla("EXCENTRICIDAD - ASD", ["Param.", "Valor", "Unid.", "Desc.", "Estado"], datos_exc_pdf,
                            [20, 25, 15, 80, 30], 'L')

                datos_cap_pdf = [
                    ("qADM:", f"{qADM:.4f}", "kN/m2", "Esfuerzo admisible", "-"),
                    ("qp1:", f"{qp1:.4f}", "kN/m2", "Carga punta Caso 1", "-"),
                    ("qt1:", f"{qt1:.4f}", "kN/m2", "Carga talon Caso 1", "-"),
                    ("qp2:", f"{qp2:.4f}", "kN/m2", "Carga punta Caso 2", "-"),
                    ("qt2:", f"{qt2:.4f}", "kN/m2", "Carga talon Caso 2", "-"),
                    ("qu1:", f"{qp1:.4f}", "kN/m2", "Capacidad max Caso 1", "-"),
                    ("qu2:", f"{qp2:.4f}", "kN/m2", "Capacidad max Caso 2", "-"),
                    ("D/C P1:", f"{DCP1:.4f}", "-", "Ratio D/C Caso 1", est_p1),
                    ("D/C P2:", f"{DCP2:.4f}", "-", "Ratio D/C Caso 2", est_p2),
                    ("FS:", "3.00", "-", "Factor de seguridad ESTATICO", "-")
                ]
                crear_tabla("CAPACIDAD PORTANTE - ASD", ["Param.", "Valor", "Unid.", "Desc.", "Estado"], datos_cap_pdf,
                            [20, 25, 15, 80, 30], 'L')

                datos_desl_pdf = [
                    ("k=", f"{k1k2:.4f}", "-", "Factor reduccion friccion y cohesion", "-"),
                    ("FU:", f"{FU:.4f}", "kN", "Fuerza desestab. total", "-"),
                    ("FR1:", f"{FR1_desl:.4f}", "kN", "Fuerza estabilizante Caso 1", "-"),
                    ("FR2:", f"{FR2_desl:.4f}", "kN", "Fuerza estabilizante Caso 2", "-"),
                    ("D/C H1:", f"{DCH1:.4f}", "-", "Ratio D/C Caso 1", est_h1),
                    ("D/C H2:", f"{DCH2:.4f}", "-", "Ratio D/C Caso 2", est_h2),
                    ("FS:", "1.60", "-", "Factor de seguridad ESTATICO", "-")
                ]
                crear_tabla("DESLIZAMIENTO - ASD", ["Param.", "Valor", "Unid.", "Desc.", "Estado"], datos_desl_pdf,
                            [20, 25, 15, 80, 30], 'L')

                pdf.add_page()
                titulo_num_pdf(8, "Condiciones de Estabilidad Estatica (LRFD)")
                v1, e1, p1, d1 = formulas_lrfd(s1, rf, Bv, c_f, mu, qADM, eM, ug)
                v2, e2, p2, d2 = formulas_lrfd(s2, rf, Bv, c_f, mu, qADM, eM, ug)
                p_suelo_s1, p_roca_d_s1, p_roca_f_s1 = formulas_lrfd_portante(s1, rf, Bv, qADM)
                p_suelo_s2, p_roca_d_s2, p_roca_f_s2 = formulas_lrfd_portante(s2, rf, Bv, qADM)
                tabla_foto4_lrfd("REVISION A LA CONDICION DE VOLTEO LRFD", [("Strength I", v1), ("Strength II", v2)], 1)
                tabla_foto4_lrfd("REVISION A LA CONDICION DE EXCENTRICIDAD LRFD",
                                 [("Strength I", e1), ("Strength II", e2)], 2)
                pdf.add_page()
                tabla_foto4_lrfd("REVISION DE LA CAPACIDAD PORTANTE LRFD - SUELO", [("Strength I", p_suelo_s1), ("Strength II", p_suelo_s2)], 3)
                tabla_portante_roca_lrfd("REVISION DE LA CAPACIDAD PORTANTE LRFD - ROCA DENTRO DEL TERCIO CENTRAL",
                                         [("Strength I", p_roca_d_s1), ("Strength II", p_roca_d_s2)])
                if pdf.get_y() > 210:
                    pdf.add_page()
                tabla_portante_roca_lrfd("REVISION DE LA CAPACIDAD PORTANTE LRFD - ROCA FUERA DEL TERCIO CENTRAL",
                                         [("Strength I", p_roca_f_s1), ("Strength II", p_roca_f_s2)])
                if pdf.get_y() > 215:
                    pdf.add_page()
                tabla_foto4_lrfd("REVISION DE DESLIZAMIENTO LRFD", [("Strength I", d1), ("Strength II", d2)], 4)

                pdf.add_page()
                titulo_num_pdf(9, "Revision Sismica")
                d_sismo = [("FPAE", f"{fpae:.2f}", "kN", "Empuje desestabilizante sismo PEQ"),
                           ("MPAE", f"{mpae:.2f}", "kNm", "Momento desestabilizante sismo MEQ"),
                           ("FPIR", f"{fpir:.2f}", "kN", "Empuje desestabilizante inercia PIR"),
                           ("MPIR", f"{mpir:.2f}", "kNm", "Momento desestabilizante inercia MIR")]
                crear_tabla("FUERZAS Y MOMENTOS SISMICOS", ["Simbolo", "Magnitud", "Unidad", "Descripcion"], d_sismo,
                            [30, 30, 20, 90], 'L')

                titulo_num_pdf(10, "Condiciones de Estabilidad Sismica (ASD)")

                eM_sis = Bv / 4.0
                mu_eq = meh + mllh + mpae + mpir
                mr1_eq = mdc + mev + mpp
                mr2_eq = mr1_eq + mllv

                dc_v1_eq = mr1_eq / mu_eq if mu_eq > 0 else 999.99
                dc_v2_eq = mr2_eq / mu_eq if mu_eq > 0 else 999.99
                est_v1_eq = "Cumple" if dc_v1_eq >= 2.0 else "No Cumple"
                est_v2_eq = "Cumple" if dc_v2_eq >= 2.0 else "No Cumple"

                fv_eq = fdc + fev
                fv2_eq = fv_eq + fllv

                e1_eq = abs((Bv / 2.0) - ((mr1_eq - mu_eq) / fv_eq)) if fv_eq > 0 else 999.99
                e2_eq = abs((Bv / 2.0) - ((mr2_eq - mu_eq) / fv2_eq)) if fv2_eq > 0 else 999.99

                dc_e1_eq = e1_eq / eM_sis if eM_sis > 0 else 999.99
                dc_e2_eq = e2_eq / eM_sis if eM_sis > 0 else 999.99
                est_e1_eq = "Cumple" if dc_e1_eq <= 1.0 else "No Cumple"
                est_e2_eq = "Cumple" if dc_e2_eq <= 1.0 else "No Cumple"

                qu1_eq = (fv_eq / Bv) * (1 + 6 * e1_eq / Bv) if Bv > 0 else 999.99
                qu2_eq = (fv2_eq / Bv) * (1 + 6 * e2_eq / Bv) if Bv > 0 else 999.99

                dcp1_eq = qADM / qu1_eq if qu1_eq > 0 else 0
                dcp2_eq = qADM / qu2_eq if qu2_eq > 0 else 0
                est_p1_eq = "Cumple" if dcp1_eq >= 1.5 else "No Cumple"
                est_p2_eq = "Cumple" if dcp2_eq >= 1.5 else "No Cumple"

                fu_eq = feh + fllh + fpae + fpir
                coef_desl_sis_asd = ug if es_gavion and not bool(rf.get("incluir_base", False)) else math.tan(math.radians(k1k2 * phi_e))
                fr1_eq = fv_eq * coef_desl_sis_asd + Bv * k1k2 * c_f + fpp
                fr2_eq = fv2_eq * coef_desl_sis_asd + Bv * k1k2 * c_f + fpp

                dch1_eq = fr1_eq / fu_eq if fu_eq > 0 else 999.99
                dch2_eq = fr2_eq / fu_eq if fu_eq > 0 else 999.99
                est_h1_eq = "Cumple" if dch1_eq >= 1.05 else "No Cumple"
                est_h2_eq = "Cumple" if dch2_eq >= 1.05 else "No Cumple"

                datos_volteo_sis_pdf = [
                    ("MU:", f"{mu_eq:.4f}", "kNm", "Momento desestab. sismo", "-"),
                    ("MR1:", f"{mr1_eq:.4f}", "kNm", "Momento estabilizante Caso 1", "-"),
                    ("MR2:", f"{mr2_eq:.4f}", "kNm", "Momento estabilizante Caso 2", "-"),
                    ("FS V1:", f"{dc_v1_eq:.4f}", "-", "Ratio D/C Caso 1", est_v1_eq),
                    ("FS V2:", f"{dc_v2_eq:.4f}", "-", "Ratio D/C Caso 2", est_v2_eq),
                    ("FS:", "2.00", "-", "Factor seguridad requerido", "-")
                ]
                crear_tabla("VOLTEO - ASD SISMICO", ["Param.", "Valor", "Unid.", "Desc.", "Estado"],
                            datos_volteo_sis_pdf, [20, 25, 15, 80, 30], 'L')

                datos_exc_sis_pdf = [
                    ("eMAX:", f"{eM_sis:.4f}", "m", "Excentricidad permitida B/4", "-"),
                    ("Fv:", f"{fv_eq:.4f}", "kN", "Fuerza vertical total", "-"),
                    ("e1:", f"{e1_eq:.4f}", "m", "Excentricidad sismica Caso 1", "-"),
                    ("e2:", f"{e2_eq:.4f}", "m", "Excentricidad sismica Caso 2", "-"),
                    ("D/C E1:", f"{dc_e1_eq:.4f}", "-", "Ratio D/C Caso 1", est_e1_eq),
                    ("D/C E2:", f"{dc_e2_eq:.4f}", "-", "Ratio D/C Caso 2", est_e2_eq),
                    ("FS:", "0.167", "-", "Factor de seguridad", "-")
                ]
                crear_tabla("EXCENTRICIDAD - ASD SISMICO", ["Param.", "Valor", "Unid.", "Desc.", "Estado"],
                            datos_exc_sis_pdf, [20, 25, 15, 80, 30], 'L')

                datos_cap_sis_pdf = [
                    ("qADM:", f"{qADM:.4f}", "kN/m2", "Esfuerzo admisible", "-"),
                    ("qp1:", f"{qu1_eq:.4f}", "kN/m2", "Carga punta Caso 1", "-"),
                    ("qt1:", f"{(fv_eq / Bv) * (1 - 6 * e1_eq / Bv) if Bv > 0 else 0:.4f}", "kN/m2",
                     "Carga talon Caso 1", "-"),
                    ("qp2:", f"{qu2_eq:.4f}", "kN/m2", "Carga punta Caso 2", "-"),
                    ("qt2:", f"{(fv2_eq / Bv) * (1 - 6 * e2_eq / Bv) if Bv > 0 else 0:.4f}", "kN/m2",
                     "Carga talon Caso 2", "-"),
                    ("qu1:", f"{qu1_eq:.4f}", "kN/m2", "Capacidad max Caso 1", "-"),
                    ("qu2:", f"{qu2_eq:.4f}", "kN/m2", "Capacidad max Caso 2", "-"),
                    ("D/C P1:", f"{dcp1_eq:.4f}", "-", "Ratio D/C Caso 1", est_p1_eq),
                    ("D/C P2:", f"{dcp2_eq:.4f}", "-", "Ratio D/C Caso 2", est_p2_eq),
                    ("FS:", "1.5", "-", "Factor de seguridad ASD", "-")
                ]
                crear_tabla("CAPACIDAD PORTANTE - ASD SISMICO", ["Param.", "Valor", "Unid.", "Desc.", "Estado"],
                            datos_cap_sis_pdf, [20, 25, 15, 80, 30], 'L')

                datos_desl_sis_pdf = [
                    ("k=", f"{k1k2:.4f}", "-", "Factor de reduccion", "-"),
                    ("FU:", f"{fu_eq:.4f}", "kN", "Fuerza desestab. total", "-"),
                    ("FR1:", f"{fr1_eq:.4f}", "kN", "Fuerza estabilizante Caso 1", "-"),
                    ("FR2:", f"{fr2_eq:.4f}", "kN", "Fuerza estabilizante Caso 2", "-"),
                    ("D/C H1:", f"{dch1_eq:.4f}", "-", "Ratio D/C Caso 1", est_h1_eq),
                    ("D/C H2:", f"{dch2_eq:.4f}", "-", "Ratio D/C Caso 2", est_h2_eq),
                    ("FS:", "1.05", "-", "Factor de seguridad sismo", "-")
                ]
                crear_tabla("DESLIZAMIENTO - ASD SISMICO", ["Param.", "Valor", "Unid.", "Desc.", "Estado"],
                            datos_desl_sis_pdf, [20, 25, 15, 80, 30], 'L')

                pdf.add_page()
                titulo_num_pdf(11, "Estabilidad Sismica (LRFD - Extreme Event I)")
                ve, ee, pe, de = formulas_lrfd(ex, rf, Bv, c_f, mu, qADM, eM_sis, ug)
                p_suelo_ex, p_roca_d_ex, p_roca_f_ex = formulas_lrfd_portante(ex, rf, Bv, qADM)
                tabla_foto4_lrfd("REVISION DE VOLTEO (SISMO)", [("Extreme I", ve)], 1)
                tabla_foto4_lrfd("REVISION DE EXCENTRICIDAD (SISMO)", [("Extreme I", ee)], 2)
                if pdf.get_y() + 65 > 272:
                    pdf.add_page()
                tabla_foto4_lrfd("REVISION PORTANTE (SISMO) - SUELO", [("Extreme I", p_suelo_ex)], 3)
                tabla_portante_roca_lrfd("REVISION PORTANTE (SISMO) - ROCA DENTRO DEL TERCIO CENTRAL",
                                         [("Extreme I", p_roca_d_ex)])
                if pdf.get_y() + 32 > 272:
                    pdf.add_page()
                tabla_portante_roca_lrfd("REVISION PORTANTE (SISMO) - ROCA FUERA DEL TERCIO CENTRAL",
                                         [("Extreme I", p_roca_f_ex)])
                if pdf.get_y() + 32 > 272:
                    pdf.add_page()
                tabla_foto4_lrfd("REVISION DE DESLIZAMIENTO (SISMO)", [("Extreme I", de)], 4)

            if self.tipo_muro_actual == "Voladizo":
                import re

                def valor_float(valor, default=0.0):
                    try:
                        return float(valor)
                    except Exception:
                        return default

                def asegurar_espacio(alto):
                    if pdf.get_y() + alto > 272:
                        pdf.add_page()

                def datos_varilla(texto):
                    texto = str(texto or "")
                    pulg = "-"
                    mm = "0.00"
                    m_pulg = re.search(r'(\d+(?:/\d+)?)\s*["]', texto)
                    if m_pulg:
                        pulg = f"{m_pulg.group(1)} pulg"
                    m_mm = re.search(r'([0-9]+(?:\.[0-9]+)?)\s*mm', texto, flags=re.I)
                    if m_mm:
                        mm = f"{float(m_mm.group(1)):.2f}"
                    return mm, pulg

                def resumen_armado(nombre, datos, var_fallback):
                    seleccionado = datos.get("principal") if isinstance(datos, dict) else None
                    if not seleccionado and var_fallback is not None:
                        try:
                            seleccionado = var_fallback.get()
                        except Exception:
                            seleccionado = ""
                    mm, pulg = datos_varilla(seleccionado)
                    sep = valor_float(datos.get("sep_principal", 0.0) if isinstance(datos, dict) else 0.0)
                    return [nombre, mm, pulg, f"{sep:.2f}", "Calculado" if sep > 0 else "Pendiente"]

                def texto_armado_png(nombre, datos, var_fallback):
                    fila = resumen_armado(nombre, datos, var_fallback)
                    return f"{nombre}\n\u03c6 {fila[2]} ({fila[1]} mm)  @ {fila[3]} cm"

                def grafico_diagrama(nombre, clave, datos, ruta):
                    try:
                        import matplotlib.pyplot as plt
                        x = list(datos.get("x", []))
                        v = list(datos.get("v", []))
                        m = list(datos.get("m", []))
                        if not x or not v or not m:
                            return None
                        n = min(len(x), len(v), len(m))
                        x, v, m = x[:n], v[:n], m[:n]
                        es_pantalla = clave == "pantalla"
                        ref_v = valor_float(datos.get("ref_v", 0.0))
                        ref_m = valor_float(datos.get("ref_m", 0.0))
                        fig_size = (3.05, 6.25) if es_pantalla else (6.2, 2.35)
                        fig, axs = plt.subplots(2, 1, figsize=fig_size, dpi=190, sharex=not es_pantalla)
                        fig.patch.set_facecolor("#F4F6F7")
                        estilos = [
                            (axs[0], v, "darkblue", "#4056D6", f"Diagrama de CORTANTE DE DISEÑO - {nombre.upper()}", "Vu P (kN)" if es_pantalla else "kN", 'b-'),
                            (axs[1], m, "#C0392B", "#E85C47", f"Diagrama de MOMENTO DE DISEÑO - {nombre.upper()}", "Mu P (kN*m)" if es_pantalla else "kN*m", 'r-'),
                        ]
                        for idx_ax, (ax, y, color, color_fallback, titulo, unidad, linefmt_pantalla) in enumerate(estilos):
                            if es_pantalla:
                                markerline, stemlines, baseline = ax.stem(x, y, linefmt=linefmt_pantalla, markerfmt='o',
                                                                           basefmt=' ', orientation='horizontal')
                                referencia = ref_v if idx_ax == 0 else ref_m
                                max_val = max(max(y) if y else 1.0, referencia)
                                min_val = min(y) if y else 0.0
                                rango = max(abs(max_val), abs(min_val), 1.0)
                                if min_val >= 0:
                                    ax.set_xlim(-0.06 * rango, max_val + 0.14 * rango)
                                elif max_val <= 0:
                                    ax.set_xlim(min_val - 0.14 * rango, 0.06 * rango)
                                else:
                                    ax.set_xlim(min_val - 0.14 * rango, max_val + 0.14 * rango)
                                ax.set_ylim(min(x) - 0.15, max(x) + 0.15)
                                if hasattr(ax, "set_box_aspect"):
                                    ax.set_box_aspect(1.25)
                                ax.set_xlabel(unidad, fontsize=7.2, color=color, fontstyle="italic", fontweight="bold")
                                ax.set_ylabel("VH PP (m)", fontsize=7.2, color=color, fontstyle="italic", fontweight="bold")
                            else:
                                markerline, stemlines, baseline = ax.stem(x, y, linefmt=color_fallback, markerfmt='o', basefmt=' ')
                                ax.set_ylabel(unidad, fontsize=7, color=color_fallback, fontweight="bold")
                            plt.setp(markerline, markersize=2.15 if es_pantalla else 2.0, markerfacecolor="white", markeredgecolor=color if es_pantalla else color_fallback, markeredgewidth=0.65)
                            plt.setp(stemlines, linewidth=0.65, color=color)
                            ax.set_title(titulo, fontsize=7.5, color="#34495E", fontstyle="italic", pad=3)
                            ax.grid(True, linewidth=0.35, alpha=0.35)
                            ax.tick_params(labelsize=6)
                            ax.set_facecolor("#FFFFFF")
                        if not es_pantalla:
                            axs[1].set_xlabel("Longitud (m)", fontsize=7, color="#34495E", fontweight="bold")
                        fig.tight_layout(pad=0.7)
                        fig.savefig(ruta, bbox_inches='tight', pad_inches=0.06)
                        plt.close(fig)
                        archivos_temporales_pdf.append(ruta)
                        return ruta
                    except Exception:
                        return None

                def grafico_resumen_armados_pdf(ruta):
                    try:
                        import matplotlib.pyplot as plt
                        import matplotlib.patches as patches
                        import math

                        perfil, ancho_total, alto_total = self._obtener_perfil_muro_esquematico()
                        if not perfil or ancho_total <= 0 or alto_total <= 0:
                            return None

                        fig, ax = plt.subplots(figsize=(6.1, 4.1), dpi=220)
                        color_muro = "#C7D0D3"
                        color_tallo = "#D8E0E2"
                        color_suelo = "#C7A979"
                        color_linea = "#2C3E50"
                        color_azul = "#21618C"

                        try:
                            H = float(self.datos_geo["H"])
                            eb = float(self.datos_geo["eb"])
                            bt = float(self.datos_geo.get("bt", 0.0))
                            alpha = float(self.datos_geo.get("alpha", 0.0))
                            refs = perfil["referencias"]
                            x_talon_inicio = refs["x_talon_inicio"]
                            x_talon_fin = refs["x_talon_fin"]
                            x_top = refs["x_pantalla_frente"] + float(self.datos_geo.get("ec", 0.0))
                            y_sup = eb + H + max(bt, 0.0) * math.tan(math.radians(alpha))
                            if x_talon_fin > x_talon_inicio:
                                ax.add_patch(patches.Polygon([(x_talon_inicio, eb), (x_talon_fin, eb), (x_talon_fin, y_sup), (x_top, eb + H)],
                                                             closed=True, facecolor=color_suelo, edgecolor=color_linea, linewidth=0.7, alpha=0.82))
                        except Exception:
                            pass

                        ax.add_patch(patches.Polygon(perfil["base"], closed=True, facecolor=color_muro, edgecolor=color_linea, linewidth=1.0))
                        ax.add_patch(patches.Polygon(perfil["tallo"], closed=True, facecolor=color_tallo, edgecolor=color_linea, linewidth=1.0))
                        ax.plot([-0.35, ancho_total + 0.35], [0, 0], color="#795548", linewidth=1.4)

                        refs = perfil["referencias"]
                        pantalla = getattr(self, "res_armado_pantalla", {})
                        talon = getattr(self, "res_armado_talon", {})
                        punta = getattr(self, "res_armado_punta", {})

                        xy_pantalla = (refs["x_pantalla_frente"], refs["y_base_superior"] + refs["altura_pantalla"] * 0.58)
                        xy_talon = ((refs["x_talon_inicio"] + refs["x_talon_fin"]) / 2.0, refs["y_base_superior"] + 0.12)
                        xy_punta = (max(refs["x_punta_fin"] * 0.45, 0.05), refs["y_base_superior"] + 0.12)

                        bbox = dict(boxstyle="round,pad=0.25,rounding_size=0.04", fc="white", ec="#D5DBDB", lw=0.8)
                        arrow = dict(arrowstyle="->", color=color_azul, lw=1.2, shrinkA=4, shrinkB=4)
                        ax.annotate(texto_armado_png("Pantalla", pantalla, getattr(self, "var_p", None)), xy=xy_pantalla,
                                    xytext=(xy_pantalla[0] - ancho_total * 0.46, xy_pantalla[1] + alto_total * 0.10),
                                    fontsize=7.8, color=color_azul, fontweight="bold", ha="right", va="center", bbox=bbox, arrowprops=arrow)
                        ax.annotate(texto_armado_png("Talon", talon, getattr(self, "var_p_talon", None)), xy=xy_talon,
                                    xytext=(xy_talon[0] + ancho_total * 0.38, xy_talon[1] + alto_total * 0.18),
                                    fontsize=7.8, color=color_azul, fontweight="bold", ha="left", va="center", bbox=bbox, arrowprops=arrow)
                        ax.annotate(texto_armado_png("Punta", punta, getattr(self, "var_p_punta", None)), xy=xy_punta,
                                    xytext=(xy_punta[0] - ancho_total * 0.18, max(0.18, xy_punta[1] - alto_total * 0.16)),
                                    fontsize=7.8, color=color_azul, fontweight="bold", ha="right", va="center", bbox=bbox, arrowprops=arrow)

                        ax.set_title("Resumen de armados estructurales", fontsize=13, color="#34495E", fontweight="bold", pad=14)
                        ax.set_aspect('equal', adjustable='box')
                        ax.set_xlim(-ancho_total * 0.25, ancho_total * 1.25)
                        ax.set_ylim(-alto_total * 0.20, alto_total * 1.18)
                        ax.axis('off')
                        fig.subplots_adjust(left=0.04, right=0.96, bottom=0.08, top=0.86)
                        fig.savefig(ruta, bbox_inches='tight', pad_inches=0.20)
                        plt.close(fig)
                        archivos_temporales_pdf.append(ruta)
                        return ruta
                    except Exception:
                        return None

                pdf.add_page()
                titulo_seccion("12. Diagramas de Momento y Cortante")
                esf = getattr(self, 'datos_esfuerzos', {})
                resumen_esfuerzos = {
                    "Pantalla": (valor_float(esf.get("vu_p", 0.0)), valor_float(esf.get("mu_p", 0.0)), "pantalla"),
                    "Talon": (valor_float(esf.get("vu_talon", 0.0)), valor_float(esf.get("mu_talon", 0.0)), "talon"),
                    "Punta": (valor_float(esf.get("vu_punta", 0.0)), valor_float(esf.get("mu_punta", 0.0)), "punta"),
                }
                diagramas = self._obtener_diagramas_resumen_diseno()

                for nombre, (vu, mu, clave) in resumen_esfuerzos.items():
                    asegurar_espacio(128 if clave == "pantalla" else 82)
                    crear_tabla(f"Resumen de esfuerzos - {nombre}", ["Parametro", "Valor", "Unidad"],
                                [("Cortante de diseno Vu", f"{vu:.3f}", "kN"), ("Momento de diseno Mu", f"{mu:.3f}", "kN*m")],
                                [80, 45, 35], 'C')
                    datos_diagrama = dict(diagramas.get(clave, {}))
                    if clave == "pantalla":
                        datos_diagrama["ref_v"] = vu
                        datos_diagrama["ref_m"] = mu
                    ruta_diag = grafico_diagrama(nombre, clave, datos_diagrama, f"temp_diagrama_{clave}.png")
                    if ruta_diag:
                        y_img = pdf.get_y()
                        if clave == "pantalla":
                            pdf.image(ruta_diag, x=66, y=y_img, w=78)
                            pdf.set_y(y_img + 150)
                        else:
                            pdf.image(ruta_diag, x=27, y=y_img, w=156)
                            pdf.set_y(y_img + 55)
                        pdf.ln(2)

                asegurar_espacio(62)
                titulo_seccion("13. Parametros de Diseno para Armados")
                arm = getattr(self, 'datos_armados', {})
                filas_param = []
                for clave, etiqueta, unidad in [
                    ("fc", "Resistencia del concreto fc", "kgf/cm2"),
                    ("fy", "Fluencia del acero fy", "kgf/cm2"),
                    ("rp", "Recubrimiento pantalla rp", "cm"),
                    ("rz", "Recubrimiento zapata rz", "cm"),
                    ("b_diseno", "Ancho de diseno b", "cm"),
                    ("phi_f", "Factor de flexion", "-"),
                    ("phi_v", "Factor de corte", "-"),
                    ("beta_1", "Factor beta 1", "-"),
                    ("gamma_e", "Factor gamma e", "-"),
                    ("Es", "Modulo del acero Es", "kgf/cm2"),
                ]:
                    if clave in arm:
                        filas_param.append((etiqueta, f"{valor_float(arm.get(clave)):.4f}", unidad))
                crear_tabla("", ["Parametro", "Valor", "Unidad"], filas_param, [90, 40, 40], 'C')

                titulo_seccion("14. Resumen de Armados")
                pantalla = getattr(self, "res_armado_pantalla", {})
                talon = getattr(self, "res_armado_talon", {})
                punta = getattr(self, "res_armado_punta", {})
                filas_armado = [
                    resumen_armado("Pantalla", pantalla, getattr(self, "var_p", None)),
                    resumen_armado("Talon", talon, getattr(self, "var_p_talon", None)),
                    resumen_armado("Punta", punta, getattr(self, "var_p_punta", None)),
                ]
                crear_tabla("ARMADO FINAL SELECCIONADO", ["Elemento", "Diametro mm", "Diametro pulg", "Separacion cm", "Estado"],
                            filas_armado, [35, 35, 40, 35, 30], 'C')
                ruta_resumen = grafico_resumen_armados_pdf("temp_resumen_armados_pdf.png")
                if ruta_resumen:
                    asegurar_espacio(112)
                    y_img = pdf.get_y() + 6
                    pdf.image(ruta_resumen, x=31, y=y_img, w=148)
                    pdf.set_y(y_img + 106)

            pdf.output(archivo)
            for ruta_tmp in archivos_temporales_pdf:
                try:
                    if os.path.exists(ruta_tmp):
                        os.remove(ruta_tmp)
                except Exception:
                    pass
            messagebox.showinfo("Exito", f"Memoria de Calculo PDF generada en:\n{archivo}")
        except Exception as e:
            messagebox.showerror("Error PDF", str(e))



def lanzar():
    import tkinter as tk
    from tkinter import ttk

    main_root = tk.Tk()
    main_root.withdraw()
    splash_root = tk.Toplevel(main_root)

    class SplashScreen:
        def __init__(self, root):
            self.root = root
            self.root.overrideredirect(True)
            w, h = 600, 350
            ws, hs = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            x, y = (ws / 2) - (w / 2), (hs / 2) - (h / 2)
            self.root.geometry(f"{w}x{h}+{int(x)}+{int(y)}")

            self.frame = tk.Frame(self.root, bg="#1a252f", highlightbackground="#2980b9", highlightthickness=2)
            self.frame.pack(fill="both", expand=True)

            tk.Label(self.frame, text='"SAM"',
                     font=("Helvetica", 30, "bold"), fg="white", bg="#1a252f").pack(pady=(28, 8))

            tk.Label(self.frame, text="SOFTWARE AUTOMATIZADO\nDE MUROS",
                     font=("Helvetica", 18, "bold"), fg="white", bg="#1a252f").pack(pady=(0, 20))

            tk.Label(self.frame, text="Análisis LRFD / ASD",
                     font=("Helvetica", 10, "bold"), fg="#3498db", bg="#1a252f").pack()

            autores_frame = tk.Frame(self.frame, bg="#1a252f")
            autores_frame.pack(side="bottom", fill="x", padx=20, pady=15)

            tk.Label(autores_frame, text="Trabajo de Titulación", font=("Helvetica", 9), fg="#7f8c8d", bg="#1a252f", justify="left").pack(side="left")
            tk.Label(autores_frame, text="Desarrollado por:\nRojas Mateo | Sari Felipe", font=("Helvetica", 9, "italic"), fg="#bdc3c7", bg="#1a252f", justify="right").pack(side="right")

            self.progreso_frame = tk.Frame(self.frame, bg="#1a252f")
            self.progreso_frame.pack(side="bottom", fill="x", padx=40, pady=10)

            self.lbl_carga = tk.Label(self.progreso_frame, text="Iniciando sistema...", font=("Helvetica", 9), fg="#bdc3c7", bg="#1a252f")
            self.lbl_carga.pack(anchor="w", pady=(0, 5))

            style = ttk.Style()
            style.theme_use('clam')
            style.configure("TProgressbar", thickness=3, background="#3498db", troughcolor="#2c3e50", bordercolor="#1a252f", lightcolor="#3498db", darkcolor="#3498db")

            self.barra = ttk.Progressbar(self.progreso_frame, style="TProgressbar", orient="horizontal", length=500, mode="determinate")
            self.barra.pack()

            self.paso = 0
            self.after_id = None
            self.actualizar_carga()

        def actualizar_carga(self):
            mensajes = [
                "Cargando librerías gráficas y motor 3D...",
                "Inicializando entorno de Matplotlib...",
                "Cargando módulos de cálculo LRFD/ASD...",
                "Preparando memoria de variables...",
                "¡Entorno listo!"
            ]
            if self.paso < 100:
                self.paso += 2
                self.barra["value"] = self.paso
                idx = min(self.paso // 20, 4)
                self.lbl_carga.config(text=mensajes[idx])
                self.after_id = self.root.after(60, self.actualizar_carga)

    splash = SplashScreen(splash_root)

    def principal():
        try:
            if splash.after_id:
                splash_root.after_cancel(splash.after_id)
        except Exception:
            pass
        Programa(main_root)
        main_root.update_idletasks()
        splash_root.destroy()
        main_root.deiconify()

    main_root.after(3200, principal)
    main_root.mainloop()
if __name__ == "__main__":
    lanzar()
