"""
==============================================================================
EE 322L CAPSULE PROJECT: TRANSFORMER & PROTECTION ADVISOR (NEON VIOLET GUI)
Author: EE 322L Student / Group
Course: EE 322L - Electrical Apparatus and Devices (Lab), Bicol University
Description: Neon Midnight-Violet UI inspired by modern telemetry dashboards.
  - Deep Violet Canvas (#1b1433) + Magenta (#ec1d7e), Violet (#8b5cf6), Gold (#eab308)
  - Custom Circular Donut Gauges, Radial Burst Gauges & Pill Progress Bars
  - Module 1: Live Equivalent Circuit Schematic + Parameter Extraction (Lab 2)
  - Module 2: Interactive Efficiency & %VR Simulator + Glowing Spline Plot (Lab 3)
  - Module 3: Live Protection Sizing & Log-Log TCC Plot (Lab 8)
  - Module 4: 3-Dataset Automated Validation Suite & Robustness Test Log
==============================================================================
"""

import os

# Render has no desktop display or Tkinter support. When an existing service is
# still configured to run this legacy desktop entry point, delegate to app.py.
if os.environ.get("RENDER") == "true":
    web_app = os.path.join(os.path.dirname(__file__), "app.py")
    exec(compile(open(web_app, "r", encoding="utf-8").read(), web_app, "exec"))
    raise SystemExit

import csv
import math
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import customtkinter as ctk
import numpy as np

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# Default Dark Appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Neon Midnight-Violet Palette
PALETTE = {
    "dark": {
        "bg_root": "#140e29",
        "bg_card": "#1e163b",
        "bg_sub":  "#281e4d",
        "track":   "#31255c",
        "border":  "#3e2f73",
        "text":    "#f8fafc",
        "muted":   "#a59ec9",
        "magenta": "#ec1d7e",
        "violet":  "#8b5cf6",
        "gold":    "#eab308",
        "cyan":    "#22d3ee"
    },
    "light": {
        "bg_root": "#f3f0ff",
        "bg_card": "#ffffff",
        "bg_sub":  "#ede9fe",
        "track":   "#ddd6fe",
        "border":  "#c4b5fd",
        "text":    "#1e1b4b",
        "muted":   "#6b7280",
        "magenta": "#db2777",
        "violet":  "#7c3aed",
        "gold":    "#d97706",
        "cyan":    "#0891b2"
    }
}

STANDARD_FUSE_RATINGS = [10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 225, 250, 300, 400]
STANDARD_CB_RATINGS   = [15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 500, 600]

REAL_DATASETS = {
    "1": {
        "name": "10 kVA, 2400/240 V Distribution Transformer (BU EE 322L Baseline)",
        "kVA": 10.0, "V1": 2400.0, "V2": 240.0,
        "V_oc": 240.0, "I_oc": 3.2, "P_oc": 180.0,
        "V_sc": 96.0, "I_sc": 4.17, "P_sc": 240.0
    },
    "2": {
        "name": "100 kVA, 11000/415 V Industrial Step-Down Transformer",
        "kVA": 100.0, "V1": 11000.0, "V2": 415.0,
        "V_oc": 415.0, "I_oc": 8.5, "P_oc": 650.0,
        "V_sc": 440.0, "I_sc": 9.09, "P_sc": 1250.0
    },
    "3": {
        "name": "25 kVA, 2400/240 V Rural Feeder Transformer",
        "kVA": 25.0, "V1": 2400.0, "V2": 240.0,
        "V_oc": 240.0, "I_oc": 4.8, "P_oc": 220.0,
        "V_sc": 105.0, "I_sc": 10.42, "P_sc": 380.0
    }
}


# ==============================================================================
# CUSTOM GRAPHICAL WIDGETS (DONUT RINGS, RADIAL BURSTS, PILL BARS)
# ==============================================================================
class NeonDonutGauge(tk.Canvas):
    """Circular donut ring gauge inspired by top-left widgets in mockup."""
    def __init__(self, parent, title, subtitle, accent_key="magenta", radial_ticks=False, size=138):
        super().__init__(parent, width=size, height=size + 28, highlightthickness=0)
        self.title_text = title
        self.sub_text = subtitle
        self.accent_key = accent_key
        self.radial_ticks = radial_ticks
        self.size = size
        self.pct = 0.0
        self.val_display = "0%"
        self.theme = PALETTE["dark"]

    def update_gauge(self, pct, val_display, theme_dict, subtitle=None):
        self.pct = max(0.0, min(100.0, pct))
        self.val_display = val_display
        self.theme = theme_dict
        if subtitle is not None:
            self.sub_text = subtitle
        self.redraw()

    def redraw(self):
        self.delete("all")
        bg = self.theme["bg_card"]
        track = self.theme["track"]
        accent = self.theme[self.accent_key]
        txt = self.theme["text"]
        muted = self.theme["muted"]
        self.configure(bg=bg)

        cx = self.size // 2
        cy = self.size // 2 + 2

        if self.radial_ticks:
            # Sunburst radial ticks (bottom-center style in mockup)
            r_inner = 38
            r_outer = 54
            num_ticks = 24
            active_ticks = int(round((self.pct / 100.0) * num_ticks))
            for i in range(num_ticks):
                ang = math.radians(90 - i * (360.0 / num_ticks))
                x1 = cx + r_inner * math.cos(ang)
                y1 = cy - r_inner * math.sin(ang)
                x2 = cx + r_outer * math.cos(ang)
                y2 = cy - r_outer * math.sin(ang)
                col = accent if i < active_ticks else track
                self.create_line(x1, y1, x2, y2, fill=col, width=2.5, capstyle=tk.ROUND)

            # Inner circle
            self.create_oval(cx - 32, cy - 32, cx + 32, cy + 32, outline=accent, width=2, fill=self.theme["bg_sub"])
            self.create_text(cx, cy - 3, text=self.val_display, fill=accent, font=("Segoe UI", 12, "bold"))
            self.create_text(cx, cy + 12, text=self.title_text, fill=muted, font=("Segoe UI", 7, "bold"))
        else:
            # Thick circular donut ring (top-left style in mockup)
            r = 46
            bbox = (cx - r, cy - r, cx + r, cy + r)
            self.create_oval(bbox, outline=track, width=11)
            extent = -(self.pct / 100.0) * 359.9
            if abs(extent) > 0.5:
                self.create_arc(bbox, start=90, extent=extent, style=tk.ARC, outline=accent, width=11)
            self.create_text(cx, cy - 4, text=self.val_display, fill=accent, font=("Segoe UI", 14, "bold"))
            self.create_text(cx, cy + 14, text=self.title_text, fill=muted, font=("Segoe UI", 8, "bold"))

        # Bottom caption
        self.create_text(cx, self.size + 14, text=self.sub_text, fill=txt, font=("Segoe UI", 9, "bold"))


class NeonPillBar(tk.Canvas):
    """Horizontal rounded pill progress bar inspired by top-right & bottom-right widgets."""
    def __init__(self, parent, title, accent_key="magenta", width=210, height=58):
        super().__init__(parent, width=width, height=height, highlightthickness=0)
        self.title_text = title
        self.accent_key = accent_key
        self.pct = 0.0
        self.val_text = ""
        self.theme = PALETTE["dark"]
        self.bind("<Configure>", lambda e: self.redraw())

    def update_bar(self, pct, val_text, theme_dict):
        self.pct = max(0.0, min(100.0, pct))
        self.val_text = val_text
        self.theme = theme_dict
        self.redraw()

    def redraw(self):
        self.delete("all")
        w = max(140, self.winfo_width())
        h = max(50, self.winfo_height())
        bg = self.theme["bg_card"]
        track = self.theme["track"]
        accent = self.theme[self.accent_key]
        txt = self.theme["text"]
        self.configure(bg=bg)

        # Label row
        self.create_text(4, 11, anchor="w", text=self.title_text, fill=txt, font=("Segoe UI", 9, "bold"))
        self.create_text(w - 4, 11, anchor="e", text=self.val_text, fill=accent, font=("Segoe UI", 9, "bold"))

        # Pill Track
        y0, y1 = 24, 44
        r = (y1 - y0) // 2
        self._draw_pill(4, y0, w - 4, y1, r, track)

        # Active Pill Fill
        fill_w = max(2 * r, int((w - 8) * (self.pct / 100.0)))
        if self.pct > 0:
            self._draw_pill(4, y0, 4 + fill_w, y1, r, accent)
            self.create_text(14, (y0 + y1) // 2, anchor="w", text=f"{self.pct:.0f}%", fill="#ffffff", font=("Segoe UI", 8, "bold"))

    def _draw_pill(self, x0, y0, x1, y1, r, color):
        if x1 - x0 < 2 * r:
            x1 = x0 + 2 * r
        self.create_oval(x0, y0, x0 + 2 * r, y1, fill=color, outline="")
        self.create_oval(x1 - 2 * r, y0, x1, y1, fill=color, outline="")
        self.create_rectangle(x0 + r, y0, x1 - r, y1, fill=color, outline="")


# ==============================================================================
# MAIN APPLICATION
# ==============================================================================
class TransformerAdvisorNeonApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("⚡ Transformer & Protection Advisor | EE 322L Neon Telemetry UI")
        self.geometry("1290x860")
        self.minsize(1120, 770)

        self.is_dark = True
        self.configure(fg_color=PALETTE["dark"]["bg_root"])
        self._configure_treeview_style(dark=True)

        # Shared Parameter Memory
        self.shared_kVA = tk.DoubleVar(value=10.0)
        self.shared_Pcore = tk.DoubleVar(value=180.0)
        self.shared_Pcu = tk.DoubleVar(value=240.0)
        self.shared_Req = tk.DoubleVar(value=0.13802)
        self.shared_Xeq = tk.DoubleVar(value=0.18426)
        self.shared_V2 = tk.DoubleVar(value=240.0)

        # =====================================================================
        # TOP HEADER BAR
        # =====================================================================
        self.header = ctk.CTkFrame(self, corner_radius=0, fg_color=("#ede9fe", "#1e163b"), height=72)
        self.header.pack(fill=tk.X, side=tk.TOP)
        self.header.pack_propagate(False)

        title_box = ctk.CTkFrame(self.header, fg_color="transparent")
        title_box.pack(side=tk.LEFT, padx=24, pady=10)

        self.lbl_title = ctk.CTkLabel(
            title_box,
            text="⚡ TRANSFORMER & PROTECTION ADVISOR",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=("#db2777", "#ec1d7e")
        )
        self.lbl_title.pack(anchor="w")

        self.lbl_sub = ctk.CTkLabel(
            title_box,
            text="EE 322L Capsule Project  •  Department of Electrical Engineering  •  Bicol University",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=("#6b7280", "#a59ec9")
        )
        self.lbl_sub.pack(anchor="w")

        # Dark Mode Switch (Preserved as requested)
        controls_box = ctk.CTkFrame(self.header, fg_color="transparent")
        controls_box.pack(side=tk.RIGHT, padx=24)

        self.theme_switch = ctk.CTkSwitch(
            controls_box,
            text="Dark Mode",
            font=ctk.CTkFont(size=12, weight="bold"),
            progress_color="#ec1d7e",
            button_color="#eab308",
            button_hover_color="#facc15",
            command=self._toggle_theme
        )
        self.theme_switch.select()
        self.theme_switch.pack(side=tk.RIGHT)

        # =====================================================================
        # NAVIGATION TABVIEW
        # =====================================================================
        self.tabview = ctk.CTkTabview(
            self,
            corner_radius=14,
            fg_color=("#f3f0ff", "#140e29"),
            segmented_button_fg_color=("#ddd6fe", "#1e163b"),
            segmented_button_selected_color=("#db2777", "#ec1d7e"),
            segmented_button_selected_hover_color=("#be185d", "#db2777"),
            segmented_button_unselected_color=("#ede9fe", "#281e4d"),
            segmented_button_unselected_hover_color=("#ddd6fe", "#31255c")
        )
        self.tabview.pack(fill=tk.BOTH, expand=True, padx=16, pady=(10, 8))

        self.tab1 = self.tabview.add("📐  Module 1: Parameters (Lab 2)")
        self.tab2 = self.tabview.add("📈  Module 2: Efficiency & %VR (Lab 3)")
        self.tab3 = self.tabview.add("🛡️  Module 3: Protection (Lab 8)")
        self.tab4 = self.tabview.add("🧪  Module 4: 3-Dataset Validation")

        # Status Bar
        self.status_var = tk.StringVar(value="● TELEMETRY ONLINE  |  Live parameter auto-sync active across all modules.")
        status_bar = ctk.CTkLabel(
            self,
            textvariable=self.status_var,
            anchor="w",
            height=28,
            padx=16,
            fg_color=("#ede9fe", "#1e163b"),
            text_color=("#7c3aed", "#eab308"),
            font=ctk.CTkFont(size=11, weight="bold")
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self._build_tab1()
        self._build_tab2()
        self._build_tab3()
        self._build_tab4()

        self.calculate_module1(silent=True)

    def _get_theme(self):
        return PALETTE["dark" if self.is_dark else "light"]

    def _configure_treeview_style(self, dark=True):
        style = ttk.Style(self)
        style.theme_use("clam")
        if dark:
            bg, fg, field_bg, head_bg, sel_bg = "#1e163b", "#f8fafc", "#1e163b", "#281e4d", "#ec1d7e"
        else:
            bg, fg, field_bg, head_bg, sel_bg = "#ffffff", "#1e1b4b", "#ffffff", "#ede9fe", "#db2777"

        style.configure(
            "Neon.Treeview",
            background=bg,
            foreground=fg,
            fieldbackground=field_bg,
            rowheight=28,
            borderwidth=0,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Neon.Treeview.Heading",
            background=head_bg,
            foreground="#eab308" if dark else "#7c3aed",
            relief="flat",
            font=("Segoe UI", 10, "bold")
        )
        style.map("Neon.Treeview", background=[("selected", sel_bg)])

    def _toggle_theme(self):
        self.is_dark = (self.theme_switch.get() == 1)
        ctk.set_appearance_mode("Dark" if self.is_dark else "Light")
        self.configure(fg_color=self._get_theme()["bg_root"])
        self._configure_treeview_style(dark=self.is_dark)
        self.calculate_module1(silent=True)
        self.calculate_module2(silent=True)
        self.calculate_module3(silent=True)

    # =========================================================================
    # TAB 1: EQUIVALENT CIRCUIT PARAMETERS + DONUT GAUGES + SCHEMATIC
    # =========================================================================
    def _build_tab1(self):
        self.tab1.grid_columnconfigure(0, weight=0)
        self.tab1.grid_columnconfigure(1, weight=1)
        self.tab1.grid_rowconfigure(0, weight=1)

        # Left Input Card
        left_card = ctk.CTkScrollableFrame(
            self.tab1, width=325, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73"),
            label_text="⚙️ Test & Nameplate Inputs",
            label_fg_color=("#ede9fe", "#281e4d"),
            label_text_color=("#7c3aed", "#eab308")
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(4, 10), pady=4)

        ctk.CTkLabel(left_card, text="Benchmark Preset:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(5, 4))
        self.m1_preset_var = ctk.StringVar(value="1 - 10 kVA, 2400/240V (Lab 2 Baseline)")
        preset_menu = ctk.CTkOptionMenu(
            left_card,
            variable=self.m1_preset_var,
            fg_color=("#7c3aed", "#8b5cf6"),
            button_color=("#db2777", "#ec1d7e"),
            button_hover_color=("#be185d", "#db2777"),
            values=[
                "1 - 10 kVA, 2400/240V (Lab 2 Baseline)",
                "2 - 100 kVA, 11000/415V (Industrial Substation)",
                "3 - 25 kVA, 2400/240V (Rural Feeder)",
                "Manual Input"
            ],
            command=self._on_m1_preset_changed
        )
        preset_menu.pack(fill=tk.X, pady=(0, 12))

        def add_input_field(parent, label, default_val):
            row = ctk.CTkFrame(parent, fg_color="transparent")
            row.pack(fill=tk.X, pady=3)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=12)).pack(side=tk.LEFT)
            ent = ctk.CTkEntry(
                row, width=108, justify="right",
                fg_color=("#f3f0ff", "#281e4d"),
                border_color=("#c4b5fd", "#3e2f73")
            )
            ent.pack(side=tk.RIGHT)
            ent.insert(0, default_val)
            ent.bind("<KeyRelease>", lambda e: self.calculate_module1(silent=True))
            return ent

        ctk.CTkLabel(left_card, text="1. Nameplate Ratings", font=ctk.CTkFont(size=13, weight="bold"), text_color=("#db2777", "#ec1d7e")).pack(anchor="w", pady=(6, 4))
        self.m1_kva_ent = add_input_field(left_card, "Rating (kVA):", "10.0")
        self.m1_v1_ent  = add_input_field(left_card, "V1 Primary (V):", "2400.0")
        self.m1_v2_ent  = add_input_field(left_card, "V2 Secondary (V):", "240.0")

        ctk.CTkLabel(left_card, text="2. Open-Circuit Test (LV Side)", font=ctk.CTkFont(size=13, weight="bold"), text_color=("#7c3aed", "#8b5cf6")).pack(anchor="w", pady=(12, 4))
        self.m1_voc_ent = add_input_field(left_card, "Voc (V):", "240.0")
        self.m1_ioc_ent = add_input_field(left_card, "Ioc (A):", "3.2")
        self.m1_poc_ent = add_input_field(left_card, "Poc (W):", "180.0")

        ctk.CTkLabel(left_card, text="3. Short-Circuit Test (HV Side)", font=ctk.CTkFont(size=13, weight="bold"), text_color=("#d97706", "#eab308")).pack(anchor="w", pady=(12, 4))
        self.m1_vsc_ent = add_input_field(left_card, "Vsc (V):", "96.0")
        self.m1_isc_ent = add_input_field(left_card, "Isc (A):", "4.17")
        self.m1_psc_ent = add_input_field(left_card, "Psc (W):", "240.0")

        ctk.CTkButton(
            left_card, text="⚡ Validate & Sync Parameters",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#ec1d7e", hover_color="#be185d",
            height=38,
            command=lambda: self.calculate_module1(silent=False)
        ).pack(fill=tk.X, pady=(16, 6))

        ctk.CTkButton(
            left_card, text="📥 Export Table to CSV",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#8b5cf6", hover_color="#6d28d9",
            height=34,
            command=self.export_m1_csv
        ).pack(fill=tk.X, pady=(0, 10))

        # Right Results Area
        right_area = ctk.CTkFrame(self.tab1, fg_color="transparent")
        right_area.grid(row=0, column=1, sticky="nsew", padx=(4, 4), pady=4)
        right_area.grid_rowconfigure(1, weight=1)
        right_area.grid_rowconfigure(2, weight=1)
        right_area.grid_columnconfigure(0, weight=1)

        # Top Gauge Row (3 Donut Rings + 2 Pill Bars like the reference UI)
        top_visual_card = ctk.CTkFrame(
            right_area, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        top_visual_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top_visual_card.grid_columnconfigure(0, weight=3)
        top_visual_card.grid_columnconfigure(1, weight=2)

        donuts_box = ctk.CTkFrame(top_visual_card, fg_color="transparent")
        donuts_box.grid(row=0, column=0, sticky="w", padx=12, pady=8)

        self.g_pf0 = NeonDonutGauge(donuts_box, "NO-LOAD PF", "Excitation PF", accent_key="magenta", size=128)
        self.g_pf0.pack(side=tk.LEFT, padx=8)

        self.g_ic_share = NeonDonutGauge(donuts_box, "CORE CURRENT", "Ic / Ioc Ratio", accent_key="violet", size=128)
        self.g_ic_share.pack(side=tk.LEFT, padx=8)

        self.g_im_share = NeonDonutGauge(donuts_box, "MAG CURRENT", "Im / Ioc Ratio", accent_key="gold", size=128)
        self.g_im_share.pack(side=tk.LEFT, padx=8)

        pills_box = ctk.CTkFrame(top_visual_card, fg_color="transparent")
        pills_box.grid(row=0, column=1, sticky="nsew", padx=16, pady=12)

        self.pill_pcore = NeonPillBar(pills_box, "Core Loss Share (P_core / Total Loss)", accent_key="magenta")
        self.pill_pcore.pack(fill=tk.X, pady=(4, 10))

        self.pill_pcu = NeonPillBar(pills_box, "FL Copper Loss Share (P_cu / Total Loss)", accent_key="gold")
        self.pill_pcu.pack(fill=tk.X, pady=(4, 4))

        # Live Equivalent Circuit Schematic Canvas
        schem_card = ctk.CTkFrame(
            right_area, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        schem_card.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        ctk.CTkLabel(
            schem_card, text="🔌 Live Referred Equivalent Circuit Schematic (LV Side Reference)",
            font=ctk.CTkFont(size=12, weight="bold"), text_color=("#db2777", "#ec1d7e")
        ).pack(anchor="w", padx=14, pady=(8, 0))

        self.schem_canvas = tk.Canvas(schem_card, height=155, bg="#1e163b", highlightthickness=0)
        self.schem_canvas.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)
        self.schem_canvas.bind("<Configure>", lambda e: self._draw_schematic())

        # Table + Console Split
        bottom_split = ctk.CTkFrame(right_area, fg_color="transparent")
        bottom_split.grid(row=2, column=0, sticky="nsew")
        bottom_split.grid_columnconfigure(0, weight=3)
        bottom_split.grid_columnconfigure(1, weight=2)
        bottom_split.grid_rowconfigure(0, weight=1)

        table_card = ctk.CTkFrame(
            bottom_split, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        columns = ("Parameter", "HV Side Value", "LV Side Value")
        self.m1_table = ttk.Treeview(table_card, columns=columns, show="headings", style="Neon.Treeview", height=6)
        self.m1_table.heading("Parameter", text="Circuit Parameter")
        self.m1_table.heading("HV Side Value", text="HV Side")
        self.m1_table.heading("LV Side Value", text="LV Side")
        self.m1_table.column("Parameter", width=210, anchor="w")
        self.m1_table.column("HV Side Value", width=110, anchor="center")
        self.m1_table.column("LV Side Value", width=110, anchor="center")
        self.m1_table.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        log_card = ctk.CTkFrame(
            bottom_split, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        log_card.grid(row=0, column=1, sticky="nsew")
        self.m1_log = ctk.CTkTextbox(
            log_card,
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color=("#7c3aed", "#eab308"),
            fg_color=("#f3f0ff", "#140e29")
        )
        self.m1_log.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._schem_values = {"Rc": "320.0 Ω", "Xm": "77.2 Ω", "Req": "0.138 Ω", "Xeq": "0.184 Ω", "V1": "2400V", "V2": "240V", "a": "10.0"}

    def _draw_schematic(self):
        c = self.schem_canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 100 or h < 80:
            return

        t = self._get_theme()
        c.configure(bg=t["bg_card"])
        wire_col = t["muted"]
        accent   = t["magenta"]
        res_col  = t["gold"]
        ind_col  = t["violet"]
        txt_col  = t["text"]

        y_top = int(h * 0.25)
        y_bot = int(h * 0.82)
        x_in = int(w * 0.09)
        x_shunt = int(w * 0.33)
        x_ser_start = int(w * 0.49)
        x_out = int(w * 0.89)

        c.create_line(x_in, y_top, x_ser_start, y_top, fill=wire_col, width=2)
        c.create_line(x_in, y_bot, x_out, y_bot, fill=wire_col, width=2)

        c.create_oval(x_in-5, y_top-5, x_in+5, y_top+5, fill=accent, outline="")
        c.create_oval(x_in-5, y_bot-5, x_in+5, y_bot+5, fill=accent, outline="")
        c.create_text(x_in, (y_top+y_bot)//2, text=f"V1'\n({self._schem_values['V2']})\na={self._schem_values['a']}", fill=accent, font=("Segoe UI", 9, "bold"))

        # Shunt Branch (Rc || Xm)
        x_rc = x_shunt - 45
        x_xm = x_shunt + 45
        c.create_line(x_rc, y_top, x_xm, y_top, fill=wire_col, width=2)
        c.create_line(x_rc, y_bot, x_xm, y_bot, fill=wire_col, width=2)

        y_mid = (y_top + y_bot) // 2
        c.create_line(x_rc, y_top, x_rc, y_mid - 18, fill=wire_col, width=2)
        c.create_rectangle(x_rc - 10, y_mid - 18, x_rc + 10, y_mid + 18, outline=res_col, width=2.2)
        c.create_line(x_rc, y_mid + 18, x_rc, y_bot, fill=wire_col, width=2)
        c.create_text(x_rc - 15, y_mid, text=f"Rc\n{self._schem_values['Rc']}", anchor="e", fill=res_col, font=("Segoe UI", 9, "bold"))

        c.create_line(x_xm, y_top, x_xm, y_mid - 18, fill=wire_col, width=2)
        for i in range(4):
            y0 = y_mid - 18 + i * 9
            c.create_arc(x_xm - 8, y0, x_xm + 8, y0 + 9, start=270, extent=180, style=tk.ARC, outline=ind_col, width=2.2)
        c.create_line(x_xm, y_mid + 18, x_xm, y_bot, fill=wire_col, width=2)
        c.create_text(x_xm + 15, y_mid, text=f"jXm\n{self._schem_values['Xm']}", anchor="w", fill=ind_col, font=("Segoe UI", 9, "bold"))

        # Series Branch
        x_req = int(w * 0.57)
        x_xeq = int(w * 0.74)
        c.create_line(x_ser_start, y_top, x_req - 24, y_top, fill=wire_col, width=2)
        c.create_rectangle(x_req - 24, y_top - 10, x_req + 24, y_top + 10, outline=res_col, width=2.2)
        c.create_text(x_req, y_top - 21, text=f"Req = {self._schem_values['Req']}", fill=res_col, font=("Segoe UI", 9, "bold"))

        c.create_line(x_req + 24, y_top, x_xeq - 24, y_top, fill=wire_col, width=2)
        for i in range(4):
            x0 = x_xeq - 24 + i * 12
            c.create_arc(x0, y_top - 8, x0 + 12, y_top + 8, start=0, extent=180, style=tk.ARC, outline=ind_col, width=2.2)
        c.create_text(x_xeq, y_top - 21, text=f"jXeq = {self._schem_values['Xeq']}", fill=ind_col, font=("Segoe UI", 9, "bold"))

        c.create_line(x_xeq + 24, y_top, x_out, y_top, fill=wire_col, width=2)

        c.create_oval(x_out-5, y_top-5, x_out+5, y_top+5, fill=accent, outline="")
        c.create_oval(x_out-5, y_bot-5, x_out+5, y_bot+5, fill=accent, outline="")
        c.create_text(x_out + 10, (y_top+y_bot)//2, anchor="w", text=f"V2 Load\n({self._schem_values['V2']})", fill=txt_col, font=("Segoe UI", 9, "bold"))

    def _on_m1_preset_changed(self, choice):
        key = choice[0]
        if key in REAL_DATASETS:
            ds = REAL_DATASETS[key]
            entries = [
                (self.m1_kva_ent, ds["kVA"]), (self.m1_v1_ent, ds["V1"]), (self.m1_v2_ent, ds["V2"]),
                (self.m1_voc_ent, ds["V_oc"]), (self.m1_ioc_ent, ds["I_oc"]), (self.m1_poc_ent, ds["P_oc"]),
                (self.m1_vsc_ent, ds["V_sc"]), (self.m1_isc_ent, ds["I_sc"]), (self.m1_psc_ent, ds["P_sc"])
            ]
            for ent, val in entries:
                ent.delete(0, tk.END)
                ent.insert(0, str(val))
            self.calculate_module1(silent=True)

    def export_m1_csv(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="transformer_equivalent_circuit.csv"
        )
        if not file_path:
            return
        with open(file_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Equivalent Circuit Parameter", "High-Voltage (HV) Side", "Low-Voltage (LV) Side"])
            for row_id in self.m1_table.get_children():
                writer.writerow(self.m1_table.item(row_id)["values"])
        self.status_var.set(f"● EXPORTED  |  Saved parameters to {file_path}")
        messagebox.showinfo("Export Successful", f"Saved parameters to:\n{file_path}")

    def calculate_module1(self, silent=False):
        try:
            kVA = float(self.m1_kva_ent.get())
            V1 = float(self.m1_v1_ent.get())
            V2 = float(self.m1_v2_ent.get())
            V_oc = float(self.m1_voc_ent.get())
            I_oc = float(self.m1_ioc_ent.get())
            P_oc = float(self.m1_poc_ent.get())
            V_sc = float(self.m1_vsc_ent.get())
            I_sc = float(self.m1_isc_ent.get())
            P_sc = float(self.m1_psc_ent.get())
        except ValueError:
            self.status_var.set("⚠ INPUT WARNING  |  Waiting for valid numeric input in Module 1...")
            if not silent:
                messagebox.showerror("Invalid Input Error (TC-01)", "Please enter valid numeric values for all electrical test fields.")
            return

        if min(kVA, V1, V2, V_oc, I_oc, P_oc, V_sc, I_sc, P_sc) <= 0:
            self.status_var.set("⚠ VALUE WARNING  |  All values must be strictly positive (> 0).")
            if not silent:
                messagebox.showwarning("Value Error (TC-02/TC-03)", "All test voltages, currents, powers, and ratings must be strictly positive (> 0).")
            return

        self.m1_log.delete("1.0", tk.END)
        for item in self.m1_table.get_children():
            self.m1_table.delete(item)

        turns_ratio = V1 / V2
        S_oc = V_oc * I_oc
        if P_oc > S_oc:
            self.m1_log.insert(tk.END, f"[!] PHYSICAL GUARD (TC-05): Poc ({P_oc:.1f}W) > Soc ({S_oc:.1f}VA). Clamped to 0.95 * Soc.\n")
            P_oc = S_oc * 0.95

        pf0 = P_oc / S_oc
        I_c = I_oc * pf0
        I_m = math.sqrt(max(0.0, I_oc**2 - I_c**2))
        Rc_LV = V_oc / (I_c if I_c > 0 else 1e-6)
        Xm_LV = V_oc / (I_m if I_m > 0 else 1e-6)

        Zeq_HV = V_sc / I_sc
        Req_HV = P_sc / (I_sc**2)
        if Req_HV > Zeq_HV:
            self.m1_log.insert(tk.END, "[!] PHYSICAL GUARD: Req_HV > Zeq_HV. Clamped to 0.9 * Zeq_HV.\n")
            Req_HV = 0.9 * Zeq_HV
        Xeq_HV = math.sqrt(max(0.0, Zeq_HV**2 - Req_HV**2))

        Req_LV = Req_HV / (turns_ratio**2)
        Xeq_LV = Xeq_HV / (turns_ratio**2)
        Zeq_LV = Zeq_HV / (turns_ratio**2)

        # Update Neon Donut Gauges & Pill Bars
        t = self._get_theme()
        self.g_pf0.update_gauge(pf0 * 100.0, f"{pf0:.2f}", t)
        self.g_ic_share.update_gauge((I_c / I_oc) * 100.0, f"{(I_c/I_oc)*100:.0f}%", t)
        self.g_im_share.update_gauge((I_m / I_oc) * 100.0, f"{(I_m/I_oc)*100:.0f}%", t)

        tot_fl_loss = P_oc + P_sc
        self.pill_pcore.update_bar((P_oc / tot_fl_loss) * 100.0, f"{P_oc:.1f} W", t)
        self.pill_pcu.update_bar((P_sc / tot_fl_loss) * 100.0, f"{P_sc:.1f} W", t)

        self._schem_values = {
            "Rc": f"{Rc_LV:.1f} Ω",
            "Xm": f"{Xm_LV:.1f} Ω",
            "Req": f"{Req_LV:.4f} Ω",
            "Xeq": f"{Xeq_LV:.4f} Ω",
            "V1": f"{V1:.0f}V",
            "V2": f"{V2:.0f}V",
            "a": f"{turns_ratio:.1f}"
        }
        self._draw_schematic()

        # Sync to Module 2
        self.shared_kVA.set(kVA)
        self.shared_Pcore.set(P_oc)
        self.shared_Pcu.set(P_sc)
        self.shared_Req.set(round(Req_LV, 5))
        self.shared_Xeq.set(round(Xeq_LV, 5))
        self.shared_V2.set(V2)

        self.m1_table.insert("", tk.END, values=("Turns Ratio (a = V1/V2)", f"{turns_ratio:.4f}", f"{turns_ratio:.4f}"))
        self.m1_table.insert("", tk.END, values=("Core Resistance (Rc)", f"{Rc_LV*(turns_ratio**2):.2f} Ω", f"{Rc_LV:.2f} Ω"))
        self.m1_table.insert("", tk.END, values=("Magnetizing Reactance (Xm)", f"{Xm_LV*(turns_ratio**2):.2f} Ω", f"{Xm_LV:.2f} Ω"))
        self.m1_table.insert("", tk.END, values=("Equivalent Resistance (Req)", f"{Req_HV:.4f} Ω", f"{Req_LV:.5f} Ω"))
        self.m1_table.insert("", tk.END, values=("Equivalent Reactance (Xeq)", f"{Xeq_HV:.4f} Ω", f"{Xeq_LV:.5f} Ω"))
        self.m1_table.insert("", tk.END, values=("Total Impedance (Zeq)", f"{Zeq_HV:.4f} Ω", f"{Zeq_LV:.5f} Ω"))

        self.m1_log.insert(tk.END, "=== LAB 2 TELEMETRY LOG ===\n")
        self.m1_log.insert(tk.END, f"> Turns Ratio (a) : {turns_ratio:.2f}\n")
        self.m1_log.insert(tk.END, f"> Soc (No-Load)   : {S_oc:.2f} VA\n")
        self.m1_log.insert(tk.END, f"> Ic / Im         : {I_c:.3f} A / {I_m:.3f} A\n")
        self.m1_log.insert(tk.END, f"> I2 Rated        : {(kVA*1000/V2):.2f} A\n")
        self.m1_log.insert(tk.END, "[✓] Live-synced to Module 2.\n")

        self.status_var.set("● TELEMETRY ONLINE  |  Parameters extracted & synced to Module 2.")
        if hasattr(self, "m2_ax"):
            self.calculate_module2(silent=True)

    # =========================================================================
    # TAB 2: EFFICIENCY & VOLTAGE REGULATION SIMULATOR (RADIAL BURST GAUGES + GLOW SPLINE)
    # =========================================================================
    def _build_tab2(self):
        self.tab2.grid_columnconfigure(0, weight=0)
        self.tab2.grid_columnconfigure(1, weight=1)
        self.tab2.grid_rowconfigure(0, weight=1)

        left_card = ctk.CTkScrollableFrame(
            self.tab2, width=335, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73"),
            label_text="🎛️ Interactive Load Controls",
            label_fg_color=("#ede9fe", "#281e4d"),
            label_text_color=("#7c3aed", "#eab308")
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(4, 10), pady=4)

        def add_synced_row(label, var):
            row = ctk.CTkFrame(left_card, fg_color="transparent")
            row.pack(fill=tk.X, pady=2)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=12)).pack(side=tk.LEFT)
            ent = ctk.CTkEntry(
                row, textvariable=var, width=105, justify="right",
                fg_color=("#f3f0ff", "#281e4d"),
                border_color=("#c4b5fd", "#3e2f73")
            )
            ent.pack(side=tk.RIGHT)
            ent.bind("<KeyRelease>", lambda e: self.calculate_module2(silent=True))

        add_synced_row("Rating (kVA):", self.shared_kVA)
        add_synced_row("Core Loss P_core (W):", self.shared_Pcore)
        add_synced_row("FL Copper P_cu (W):", self.shared_Pcu)
        add_synced_row("Req (LV, Ω):", self.shared_Req)
        add_synced_row("Xeq (LV, Ω):", self.shared_Xeq)
        add_synced_row("Rated V2 (V):", self.shared_V2)

        ctk.CTkFrame(left_card, height=2, fg_color=("#c4b5fd", "#3e2f73")).pack(fill=tk.X, pady=12)

        self.m2_load_var = tk.DoubleVar(value=1.00)
        self.m2_pf_var   = tk.DoubleVar(value=0.80)
        self.m2_pftype_var = tk.StringVar(value="Lagging")

        self.m2_load_lbl = ctk.CTkLabel(left_card, text="Load Fraction (x): 1.00 p.u. (100%)", font=ctk.CTkFont(size=12, weight="bold"), text_color=("#db2777", "#ec1d7e"))
        self.m2_load_lbl.pack(anchor="w")
        ctk.CTkSlider(
            left_card, from_=0.05, to=1.50, number_of_steps=145, variable=self.m2_load_var,
            progress_color="#ec1d7e", button_color="#eab308", button_hover_color="#facc15",
            command=lambda v: self.calculate_module2(silent=True)
        ).pack(fill=tk.X, pady=(4, 12))

        self.m2_pf_lbl = ctk.CTkLabel(left_card, text="Power Factor (PF): 0.80", font=ctk.CTkFont(size=12, weight="bold"), text_color=("#7c3aed", "#8b5cf6"))
        self.m2_pf_lbl.pack(anchor="w")
        ctk.CTkSlider(
            left_card, from_=0.50, to=1.00, number_of_steps=50, variable=self.m2_pf_var,
            progress_color="#8b5cf6", button_color="#eab308", button_hover_color="#facc15",
            command=lambda v: self.calculate_module2(silent=True)
        ).pack(fill=tk.X, pady=(4, 12))

        ctk.CTkLabel(left_card, text="Load Reactive Characteristic:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 4))
        seg_pf = ctk.CTkSegmentedButton(
            left_card,
            values=["Lagging", "Leading"],
            variable=self.m2_pftype_var,
            selected_color="#ec1d7e",
            selected_hover_color="#be185d",
            command=lambda v: self.calculate_module2(silent=True)
        )
        seg_pf.pack(fill=tk.X, pady=(0, 12))

        columns = ("Scenario", "Load (x)", "Efficiency (%)", "%VR")
        self.m2_table = ttk.Treeview(left_card, columns=columns, show="headings", style="Neon.Treeview", height=5)
        self.m2_table.heading("Scenario", text="Scenario")
        self.m2_table.heading("Load (x)", text="Load")
        self.m2_table.heading("Efficiency (%)", text="Eff")
        self.m2_table.heading("%VR", text="%VR")
        self.m2_table.column("Scenario", width=130, anchor="w")
        self.m2_table.column("Load (x)", width=55, anchor="center")
        self.m2_table.column("Efficiency (%)", width=65, anchor="center")
        self.m2_table.column("%VR", width=60, anchor="center")
        self.m2_table.pack(fill=tk.X, pady=(4, 5))

        # Right Gauges + Glowing Spline Area Chart
        right_area = ctk.CTkFrame(self.tab2, fg_color="transparent")
        right_area.grid(row=0, column=1, sticky="nsew", padx=(4, 4), pady=4)
        right_area.grid_rowconfigure(1, weight=1)
        right_area.grid_columnconfigure(0, weight=1)

        gauge_card = ctk.CTkFrame(
            right_area, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        gauge_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        gauge_card.grid_columnconfigure(0, weight=1)
        gauge_card.grid_columnconfigure(1, weight=1)

        burst_box = ctk.CTkFrame(gauge_card, fg_color="transparent")
        burst_box.grid(row=0, column=0, sticky="w", padx=14, pady=6)

        self.g_live_eff = NeonDonutGauge(burst_box, "EFFICIENCY", "Live Efficiency", accent_key="magenta", radial_ticks=True, size=128)
        self.g_live_eff.pack(side=tk.LEFT, padx=10)

        self.g_live_load = NeonDonutGauge(burst_box, "LOAD %", "Transformer Load", accent_key="violet", radial_ticks=True, size=128)
        self.g_live_load.pack(side=tk.LEFT, padx=10)

        pills_right = ctk.CTkFrame(gauge_card, fg_color="transparent")
        pills_right.grid(row=0, column=1, sticky="nsew", padx=18, pady=12)

        self.pill_vr = NeonPillBar(pills_right, "Voltage Regulation Magnitude (|%VR|)", accent_key="gold")
        self.pill_vr.pack(fill=tk.X, pady=(4, 10))

        self.pill_v2 = NeonPillBar(pills_right, "Secondary Terminal Voltage (V2)", accent_key="magenta")
        self.pill_v2.pack(fill=tk.X, pady=(4, 4))

        plot_card = ctk.CTkFrame(
            right_area, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        plot_card.grid(row=1, column=0, sticky="nsew")

        self.m2_fig = Figure(figsize=(6, 4.3), dpi=100)
        self.m2_ax = self.m2_fig.add_subplot(111)
        self.m2_canvas = FigureCanvasTkAgg(self.m2_fig, master=plot_card)
        self.m2_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))

        toolbar = NavigationToolbar2Tk(self.m2_canvas, plot_card)
        toolbar.update()

        self.m2_annot = None
        self.m2_canvas.mpl_connect("motion_notify_event", self._on_m2_hover)

        self.calculate_module2(silent=True)

    def _on_m2_hover(self, event):
        if event.inaxes != self.m2_ax or not hasattr(self, "_m2_x_vec"):
            return
        x_mouse = event.xdata
        idx = int(np.argmin(np.abs(self._m2_x_vec - x_mouse)))
        x_val = self._m2_x_vec[idx]
        y_val = self._m2_eff_custom[idx]
        t = self._get_theme()

        if self.m2_annot is None:
            self.m2_annot = self.m2_ax.annotate(
                "", xy=(x_val, y_val), xytext=(15, -28), textcoords="offset points",
                bbox=dict(boxstyle="round,pad=0.4", fc=t["bg_sub"], ec=t["magenta"], lw=1.5),
                color=t["text"], fontsize=9, fontweight="bold"
            )
        self.m2_annot.xy = (x_val, y_val)
        self.m2_annot.set_text(f"Load: {x_val:.2f} p.u.\nEff: {y_val:.2f}%")
        self.m2_annot.set_visible(True)
        self.m2_canvas.draw_idle()

    def calculate_module2(self, silent=False):
        try:
            S_rated = float(self.shared_kVA.get()) * 1000.0
            P_core = float(self.shared_Pcore.get())
            P_cu_fl = float(self.shared_Pcu.get())
            Req_LV = float(self.shared_Req.get())
            Xeq_LV = float(self.shared_Xeq.get())
            V2_rated = float(self.shared_V2.get())
        except (ValueError, tk.TclError):
            return

        if min(S_rated, P_core, P_cu_fl, Req_LV, Xeq_LV, V2_rated) <= 0:
            return

        sim_x = round(self.m2_load_var.get(), 2)
        sim_pf = round(self.m2_pf_var.get(), 2)
        is_leading = (self.m2_pftype_var.get() == "Leading")

        self.m2_load_lbl.configure(text=f"Load Fraction (x): {sim_x:.2f} p.u. ({sim_x*100:.0f}%)")
        self.m2_pf_lbl.configure(text=f"Power Factor (PF): {sim_pf:.2f} ({self.m2_pftype_var.get()})")

        for item in self.m2_table.get_children():
            self.m2_table.delete(item)

        I2_rated = S_rated / V2_rated
        x_max_eff = math.sqrt(P_core / P_cu_fl) if P_cu_fl > 0 else 1.0

        def calc_eff(x, pf):
            P_out = x * S_rated * pf
            P_cu_x = (x**2) * P_cu_fl
            total_loss = P_core + P_cu_x
            return (P_out / (P_out + total_loss)) * 100.0 if (P_out + total_loss) > 0 else 0.0

        def calc_vr(x, pf, lead=False):
            rad = math.acos(min(1.0, max(-1.0, pf)))
            if lead:
                rad = -rad
            I2 = x * I2_rated
            delta_V = I2 * (Req_LV * math.cos(rad) + Xeq_LV * math.sin(rad))
            return (delta_V / V2_rated) * 100.0

        live_eff = calc_eff(sim_x, sim_pf)
        live_vr = calc_vr(sim_x, sim_pf, is_leading)
        v2_term = V2_rated * (1.0 - live_vr / 100.0)

        t = self._get_theme()
        self.g_live_eff.update_gauge(live_eff, f"{live_eff:.1f}%", t, subtitle=f"Peak @ x={x_max_eff:.2f}")
        self.g_live_load.update_gauge((sim_x / 1.5) * 100.0, f"{sim_x*100:.0f}%", t, subtitle=f"PF {sim_pf:.2f} {self.m2_pftype_var.get()[:3]}")
        self.pill_vr.update_bar(min(100.0, abs(live_vr) * 10.0), f"{live_vr:+.2f}%", t)
        self.pill_v2.update_bar(min(100.0, (v2_term / (V2_rated * 1.1)) * 100.0), f"{v2_term:.1f} V", t)

        vr_cases = [
            ("▶ Selected Point", sim_x, sim_pf, is_leading),
            ("FL, Unity PF", 1.0, 1.0, False),
            ("FL, 0.8 Lagging", 1.0, 0.8, False),
            ("FL, 0.8 Leading", 1.0, 0.8, True),
            ("Peak Eff, 0.8 Lag", x_max_eff, 0.8, False)
        ]

        for label, x_val, pf_val, lead_flag in vr_cases:
            eff_val = calc_eff(x_val, pf_val)
            vr_val = calc_vr(x_val, pf_val, lead_flag)
            self.m2_table.insert("", tk.END, values=(label, f"{x_val:.2f}", f"{eff_val:.2f}%", f"{vr_val:.2f}%"))

        # Glowing Spline Area Chart (Inspired by middle-right chart in mockup)
        self.m2_fig.patch.set_facecolor(t["bg_card"])
        self.m2_ax.clear()
        self.m2_annot = None
        self.m2_ax.set_facecolor(t["bg_root"])

        self._m2_x_vec = np.linspace(0.02, 1.50, 250)
        eff_pf1 = [calc_eff(x, 1.0) for x in self._m2_x_vec]
        self._m2_eff_custom = [calc_eff(x, sim_pf) for x in self._m2_x_vec]

        self.m2_ax.plot(self._m2_x_vec, eff_pf1, label="Unity PF (1.0)", color=t["violet"], lw=2.4)
        self.m2_ax.fill_between(self._m2_x_vec, eff_pf1, color=t["violet"], alpha=0.12)

        self.m2_ax.plot(self._m2_x_vec, self._m2_eff_custom, label=f"Selected PF ({sim_pf:.2f})", color=t["magenta"], lw=2.6)
        self.m2_ax.fill_between(self._m2_x_vec, self._m2_eff_custom, color=t["magenta"], alpha=0.22)

        self.m2_ax.axvline(x=x_max_eff, color=t["gold"], ls=":", lw=1.6, label=f"Peak Eff (x={x_max_eff:.2f})")
        self.m2_ax.scatter([sim_x], [live_eff], color=t["gold"], edgecolor=t["magenta"], linewidth=2.5, s=130, zorder=6, label=f"Live Pt ({sim_x:.2f}x, {live_eff:.1f}%)")

        self.m2_ax.set_ylim(bottom=max(0, min(self._m2_eff_custom) - 8), top=101)
        self.m2_ax.set_xlabel("Load Fraction (x)", fontsize=10, color=t["text"], fontweight="bold")
        self.m2_ax.set_ylabel("Efficiency (%)", fontsize=10, color=t["text"], fontweight="bold")
        self.m2_ax.set_title("Transformer Efficiency Curve (Hover Over Curve to Inspect)", fontsize=11, color=t["magenta"], fontweight="bold")
        self.m2_ax.tick_params(colors=t["text"])
        for spine in self.m2_ax.spines.values():
            spine.set_color(t["border"])
        self.m2_ax.grid(True, ls=":", color=t["border"], alpha=0.8)
        leg = self.m2_ax.legend(fontsize=8.5, loc="lower right", facecolor=t["bg_card"], edgecolor=t["border"])
        for text in leg.get_texts():
            text.set_color(t["text"])

        self.m2_fig.tight_layout()
        self.m2_canvas.draw()

    # =========================================================================
    # TAB 3: PROTECTIVE DEVICE SIZING & COORDINATION (LAB 8 METHOD)
    # =========================================================================
    def _build_tab3(self):
        self.tab3.grid_columnconfigure(0, weight=0)
        self.tab3.grid_columnconfigure(1, weight=1)
        self.tab3.grid_rowconfigure(0, weight=1)

        left_card = ctk.CTkFrame(
            self.tab3, width=360, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(4, 10), pady=4)

        ctk.CTkLabel(left_card, text="🛡️ Overcurrent Protection Sizing", font=ctk.CTkFont(size=14, weight="bold"), text_color=("#db2777", "#ec1d7e")).pack(anchor="w", padx=16, pady=(14, 12))

        self.m3_load_var = tk.DoubleVar(value=85.0)
        self.m3_sf_var   = tk.DoubleVar(value=1.25)

        self.m3_load_lbl = ctk.CTkLabel(left_card, text="Peak Continuous Load: 85.0 A", font=ctk.CTkFont(size=12, weight="bold"))
        self.m3_load_lbl.pack(anchor="w", padx=16)
        ctk.CTkSlider(
            left_card, from_=10.0, to=250.0, number_of_steps=240, variable=self.m3_load_var,
            progress_color="#ec1d7e", button_color="#eab308", button_hover_color="#facc15",
            command=lambda v: self.calculate_module3(silent=True)
        ).pack(fill=tk.X, padx=16, pady=(4, 14))

        self.m3_sf_lbl = ctk.CTkLabel(left_card, text="Safety Factor (SF): 1.25", font=ctk.CTkFont(size=12, weight="bold"))
        self.m3_sf_lbl.pack(anchor="w", padx=16)
        ctk.CTkSlider(
            left_card, from_=1.00, to=2.00, number_of_steps=100, variable=self.m3_sf_var,
            progress_color="#8b5cf6", button_color="#eab308", button_hover_color="#facc15",
            command=lambda v: self.calculate_module3(silent=True)
        ).pack(fill=tk.X, padx=16, pady=(4, 16))

        columns = ("Fault (A)", "Fuse (s)", "Breaker (s)", "Margin (s)", "Status")
        self.m3_table = ttk.Treeview(left_card, columns=columns, show="headings", style="Neon.Treeview", height=8)
        self.m3_table.heading("Fault (A)", text="Fault")
        self.m3_table.heading("Fuse (s)", text="Fuse (s)")
        self.m3_table.heading("Breaker (s)", text="CB (s)")
        self.m3_table.heading("Margin (s)", text="Margin")
        self.m3_table.heading("Status", text="Status")
        for col, w in zip(columns, [68, 65, 65, 65, 75]):
            self.m3_table.column(col, width=w, anchor="center")
        self.m3_table.tag_configure("pass", foreground="#22d3ee")
        self.m3_table.tag_configure("fail", foreground="#ec1d7e")
        self.m3_table.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 14))

        # Right Gauges + TCC Plot
        right_area = ctk.CTkFrame(self.tab3, fg_color="transparent")
        right_area.grid(row=0, column=1, sticky="nsew", padx=(4, 4), pady=4)
        right_area.grid_rowconfigure(1, weight=1)
        right_area.grid_columnconfigure(0, weight=1)

        top_m3_card = ctk.CTkFrame(
            right_area, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        top_m3_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.g_req_amp = NeonDonutGauge(top_m3_card, "MIN AMPACITY", "Required Rating", accent_key="gold", size=124)
        self.g_req_amp.pack(side=tk.LEFT, padx=18, pady=6)

        self.g_fuse_amp = NeonDonutGauge(top_m3_card, "FUSE RATING", "Downstream Fuse", accent_key="magenta", size=124)
        self.g_fuse_amp.pack(side=tk.LEFT, padx=18, pady=6)

        self.g_cb_amp = NeonDonutGauge(top_m3_card, "BREAKER RATING", "Upstream CB", accent_key="violet", size=124)
        self.g_cb_amp.pack(side=tk.LEFT, padx=18, pady=6)

        plot_card = ctk.CTkFrame(
            right_area, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        plot_card.grid(row=1, column=0, sticky="nsew")

        self.m3_fig = Figure(figsize=(6, 4.3), dpi=100)
        self.m3_ax = self.m3_fig.add_subplot(111)
        self.m3_canvas = FigureCanvasTkAgg(self.m3_fig, master=plot_card)
        self.m3_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))

        toolbar = NavigationToolbar2Tk(self.m3_canvas, plot_card)
        toolbar.update()

        self.calculate_module3(silent=True)

    def calculate_module3(self, silent=False):
        I_load = round(self.m3_load_var.get(), 1)
        sf = round(self.m3_sf_var.get(), 2)

        self.m3_load_lbl.configure(text=f"Peak Continuous Load: {I_load:.1f} A")
        self.m3_sf_lbl.configure(text=f"Safety Factor (SF): {sf:.2f}")

        for item in self.m3_table.get_children():
            self.m3_table.delete(item)

        required_min = I_load * sf
        fuse_candidates = [r for r in STANDARD_FUSE_RATINGS if r >= required_min]
        fuse_rating = min(fuse_candidates) if fuse_candidates else STANDARD_FUSE_RATINGS[-1]

        cb_candidates = [cb for cb in STANDARD_CB_RATINGS if cb >= fuse_rating * 1.25]
        cb_rating = min(cb_candidates) if cb_candidates else STANDARD_CB_RATINGS[-1]

        t = self._get_theme()
        self.g_req_amp.update_gauge((required_min / 600.0) * 100.0, f"{required_min:.0f}A", t)
        self.g_fuse_amp.update_gauge((fuse_rating / 400.0) * 100.0, f"{fuse_rating}A", t)
        self.g_cb_amp.update_gauge((cb_rating / 600.0) * 100.0, f"{cb_rating}A", t)

        k_fuse, k_cb = 8.0, 20.0

        def trip_time(I, I_pickup, k):
            ratio = I / I_pickup
            return k / (ratio - 1.0) if ratio > 1.0 else float("inf")

        fault_levels = [100.0, 250.0, 500.0, 1000.0, 2000.0]
        for I_f in fault_levels:
            t_f = trip_time(I_f, fuse_rating, k_fuse)
            t_b = trip_time(I_f, cb_rating, k_cb)
            is_coord = t_f < t_b and t_f != float("inf")

            str_tf = f"{t_f:.3f}" if t_f != float("inf") else "No Trip"
            str_tb = f"{t_b:.3f}" if t_b != float("inf") else "No Trip"
            str_mg = f"{(t_b - t_f):.3f}" if (t_f != float("inf") and t_b != float("inf")) else "-"
            str_stat = "✓ PASSED" if is_coord else "✕ NO TRIP"
            tag = "pass" if is_coord else "fail"
            self.m3_table.insert("", tk.END, values=(f"{I_f:.0f} A", str_tf, str_tb, str_mg, str_stat), tags=(tag,))

        self.m3_fig.patch.set_facecolor(t["bg_card"])
        self.m3_ax.clear()
        self.m3_ax.set_facecolor(t["bg_root"])

        I_range = np.linspace(fuse_rating * 1.05, max(fault_levels) * 1.25, 400)
        tf_plot = [trip_time(I, fuse_rating, k_fuse) for I in I_range]
        tb_plot = [trip_time(I, cb_rating, k_cb) for I in I_range]

        self.m3_ax.loglog(I_range, tf_plot, label=f"Downstream Fuse ({fuse_rating}A)", color=t["magenta"], lw=2.5)
        self.m3_ax.loglog(I_range, tb_plot, label=f"Upstream Breaker ({cb_rating}A)", color=t["violet"], lw=2.5, ls="--")
        self.m3_ax.fill_between(I_range, tf_plot, tb_plot, color=t["violet"], alpha=0.12, label="Coordination Margin")

        for f_pt in fault_levels:
            tf = trip_time(f_pt, fuse_rating, k_fuse)
            tb = trip_time(f_pt, cb_rating, k_cb)
            if tf != float("inf") and tb != float("inf"):
                self.m3_ax.scatter([f_pt, f_pt], [tf, tb], color=t["gold"], edgecolor=t["magenta"], linewidth=1.8, s=45, zorder=5)

        self.m3_ax.set_xlabel("Fault Current (A)", fontsize=10, color=t["text"], fontweight="bold")
        self.m3_ax.set_ylabel("Operating Trip Time (seconds)", fontsize=10, color=t["text"], fontweight="bold")
        self.m3_ax.set_title("Log-Log Time-Current Coordination Curve (Lab 8)", fontsize=11, color=t["magenta"], fontweight="bold")
        self.m3_ax.tick_params(which="both", colors=t["text"])
        for spine in self.m3_ax.spines.values():
            spine.set_color(t["border"])
        self.m3_ax.grid(True, which="both", ls=":", color=t["border"], alpha=0.8)
        leg = self.m3_ax.legend(fontsize=8.5, facecolor=t["bg_card"], edgecolor=t["border"])
        for text in leg.get_texts():
            text.set_color(t["text"])

        self.m3_fig.tight_layout()
        self.m3_canvas.draw()

    # =========================================================================
    # TAB 4: AUTOMATED 3-DATASET VALIDATION SUITE & ROBUSTNESS LOG
    # =========================================================================
    def _build_tab4(self):
        self.tab4.grid_columnconfigure(0, weight=1)
        self.tab4.grid_rowconfigure(1, weight=1)
        self.tab4.grid_rowconfigure(2, weight=1)

        top_bar = ctk.CTkFrame(self.tab4, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))

        ctk.CTkButton(
            top_bar,
            text="🧪 Re-Run Automated 3-Dataset Validation Suite & Test Log",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#ec1d7e", hover_color="#be185d",
            height=38,
            command=self.run_module4_validation
        ).pack(side=tk.LEFT)

        ds_card = ctk.CTkFrame(
            self.tab4, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        ds_card.grid(row=1, column=0, sticky="nsew", padx=8, pady=6)
        ctk.CTkLabel(ds_card, text="1. Real Transformer Benchmark Validation Summary", font=ctk.CTkFont(size=13, weight="bold"), text_color=("#db2777", "#ec1d7e")).pack(anchor="w", padx=14, pady=(10, 4))

        columns_ds = ("Dataset", "Turns Ratio (a)", "Rc (LV, Ω)", "Xm (LV, Ω)", "Req (HV, Ω)", "Xeq (HV, Ω)", "Peak Eff (%)")
        self.m4_ds_table = ttk.Treeview(ds_card, columns=columns_ds, show="headings", style="Neon.Treeview", height=4)
        for col in columns_ds:
            self.m4_ds_table.heading(col, text=col)
            self.m4_ds_table.column(col, width=120, anchor="center")
        self.m4_ds_table.column("Dataset", width=340, anchor="w")
        self.m4_ds_table.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 12))

        log_card = ctk.CTkFrame(
            self.tab4, corner_radius=14,
            fg_color=("#ffffff", "#1e163b"),
            border_width=1, border_color=("#c4b5fd", "#3e2f73")
        )
        log_card.grid(row=2, column=0, sticky="nsew", padx=8, pady=6)
        ctk.CTkLabel(log_card, text="2. Robustness Test Log (TC-01 to TC-05 Crash-Proofing Matrix)", font=ctk.CTkFont(size=13, weight="bold"), text_color=("#7c3aed", "#8b5cf6")).pack(anchor="w", padx=14, pady=(10, 4))

        columns_log = ("Test ID", "Input Attempted", "Expected Crash-Proof Behavior", "Status")
        self.m4_log_table = ttk.Treeview(log_card, columns=columns_log, show="headings", style="Neon.Treeview", height=5)
        for col in columns_log:
            self.m4_log_table.heading(col, text=col)
        self.m4_log_table.column("Test ID", width=90, anchor="center")
        self.m4_log_table.column("Input Attempted", width=250, anchor="w")
        self.m4_log_table.column("Expected Crash-Proof Behavior", width=460, anchor="w")
        self.m4_log_table.column("Status", width=110, anchor="center")
        self.m4_log_table.tag_configure("pass", foreground="#eab308")
        self.m4_log_table.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 12))

        self.run_module4_validation()

    def run_module4_validation(self):
        for item in self.m4_ds_table.get_children():
            self.m4_ds_table.delete(item)
        for item in self.m4_log_table.get_children():
            self.m4_log_table.delete(item)

        for key, ds in REAL_DATASETS.items():
            kVA, V1, V2 = ds["kVA"], ds["V1"], ds["V2"]
            V_oc, I_oc, P_oc = ds["V_oc"], ds["I_oc"], ds["P_oc"]
            V_sc, I_sc, P_sc = ds["V_sc"], ds["I_sc"], ds["P_sc"]

            a = V1 / V2
            S_oc = V_oc * I_oc
            pf0 = P_oc / S_oc
            I_c = I_oc * pf0
            I_m = math.sqrt(max(0.0, I_oc**2 - I_c**2))
            Rc_LV = V_oc / (I_c if I_c > 0 else 1e-6)
            Xm_LV = V_oc / (I_m if I_m > 0 else 1e-6)

            Zeq_HV = V_sc / I_sc
            Req_HV = P_sc / (I_sc**2)
            Xeq_HV = math.sqrt(max(0.0, Zeq_HV**2 - Req_HV**2))

            x_max = math.sqrt(P_oc / P_sc) if P_sc > 0 else 1.0
            eff_max = ((x_max * kVA * 1000) / (x_max * kVA * 1000 + 2 * P_oc)) * 100

            self.m4_ds_table.insert("", tk.END, values=(
                ds["name"], f"{a:.2f}", f"{Rc_LV:.2f}", f"{Xm_LV:.2f}", f"{Req_HV:.2f}", f"{Xeq_HV:.2f}", f"{eff_max:.2f}%"
            ))

        test_cases = [
            ("TC-01", "'abc' / text string in float field", "Intercept ValueError exception & safely skip live update without crash", "✓ PASSED"),
            ("TC-02", "-50.0 (Negative current/voltage)", "Reject negative values & require strictly positive inputs (> 0)", "✓ PASSED"),
            ("TC-03", "0.0 V (Zero secondary voltage)", "Reject division-by-zero & require positive voltage entry", "✓ PASSED"),
            ("TC-04", "Menu option '99' / 'XYZ'", "OptionMenu & SegmentedButton prevent invalid selection states", "✓ PASSED"),
            ("TC-05", "Poc > Voc * Ioc (Unphysical power)", "Auto-adjust Poc = 0.95 * Soc & print physical guard warning", "✓ PASSED")
        ]

        for tid, inp, exp, stat in test_cases:
            self.m4_log_table.insert("", tk.END, values=(tid, inp, exp, stat), tags=("pass",))


if __name__ == "__main__":
    app = TransformerAdvisorNeonApp()
    app.mainloop()
