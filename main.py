import tkinter as tk
from tkinter import ttk
import os
import threading
from brightness_engine import BrightnessEngine
from tray_manager import TrayManager
from autostart import is_autostart_enabled, set_autostart
from scheduler import AutoScheduler, load_config, save_config

class ModernFramelessApp:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True) # Janela sem bordas nativas
        
        # Dimensoes compactas e proporcionais
        self.width = 440
        self.height = 530
        self.root.geometry(f"{self.width}x{self.height}")
        self.root.configure(bg="#121214")

        # Centralizar na tela
        self._center_window(self.width, self.height)

        # Configurar icone se existir
        icon_path = os.path.join(os.path.dirname(__file__), "app_icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except Exception:
                pass

        # Carregar configuracoes salvas
        self.config = load_config()

        # Motores
        self.engine = BrightnessEngine()

        # Variaveis de Estado
        self.brightness_var = tk.IntVar(value=75)
        self.warmth_var = tk.IntVar(value=0) # 0% ate 100%
        self.always_on_top_var = tk.BooleanVar(value=self.config.get("always_on_top", False))
        self.autostart_var = tk.BooleanVar(value=is_autostart_enabled())
        self.auto_schedule_var = tk.BooleanVar(value=self.config.get("auto_schedule", True))

        # Controle de slots agendados
        self._last_applied_slot_id = None

        # Controle de Debounce para DDC/CI
        self._bright_debounce_job = None
        self._warmth_debounce_job = None

        # Variaveis de arraste da janela
        self._drag_start_x = 0
        self._drag_start_y = 0

        # Estilos TTK
        self._setup_styles()

        # Construir UI sem bordas
        self._build_ui()

        # Configurar Bandeja do Sistema
        self._setup_tray()

        # Deteccao inicial de monitores
        self._detect_monitors()

        # Aplicar Always on top salvo
        self._toggle_always_on_top()

        # Iniciar verificacao do agendador automatico
        self._check_schedule_loop(force_first_run=True)

    def _center_window(self, width, height):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(50, (sw - width) // 2)
        y = max(50, (sh - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure("Main.TFrame", background="#121214")
        style.configure("Border.TFrame", background="#2a2a32")
        style.configure("Card.TFrame", background="#1c1c21")
        
        style.configure("TLabel", background="#121214", foreground="#f4f4f5", font=("Segoe UI", 9))
        style.configure("Card.TLabel", background="#1c1c21", foreground="#f4f4f5", font=("Segoe UI", 9))
        style.configure("CardMuted.TLabel", background="#1c1c21", foreground="#71717a", font=("Segoe UI", 8))
        style.configure("Highlight.TLabel", background="#1c1c21", foreground="#38bdf8", font=("Segoe UI", 8, "bold"))
        
        style.configure("Brightness.Horizontal.TScale",
                        background="#1c1c21",
                        troughcolor="#2e2e38",
                        sliderthickness=15)

        style.configure("Warmth.Horizontal.TScale",
                        background="#1c1c21",
                        troughcolor="#3d2a1d",
                        sliderthickness=15)

        style.configure("TCheckbutton", 
                        background="#121214", 
                        foreground="#d4d4d8", 
                        font=("Segoe UI", 8))
        style.map("TCheckbutton", 
                  background=[("active", "#121214")],
                  foreground=[("active", "#38bdf8")])

        style.configure("Card.TCheckbutton", 
                        background="#1c1c21", 
                        foreground="#f4f4f5", 
                        font=("Segoe UI", 9, "bold"))
        style.map("Card.TCheckbutton", 
                  background=[("active", "#1c1c21")],
                  foreground=[("active", "#38bdf8")])

    def _build_ui(self):
        border_frame = ttk.Frame(self.root, style="Border.TFrame", padding=1)
        border_frame.pack(fill="both", expand=True)

        self.container = ttk.Frame(border_frame, style="Main.TFrame")
        self.container.pack(fill="both", expand=True)

        # 1. Barra de Titulo Customizada
        self._build_title_bar()

        # Conteudo Principal com Espacamento Enxuto
        content = ttk.Frame(self.container, style="Main.TFrame", padding="14 8 14 8")
        content.pack(fill="both", expand=True)

        # 2. Card de Modo Noturno Automatico (Agendador por Horario)
        self._build_auto_schedule_card(content)

        # 3. Card de Brilho
        self._build_brightness_card(content)

        # 4. Card de Calor / Anti Luz Azul
        self._build_warmth_card(content)

        # 5. Modos Combinados
        self._build_presets_section(content)

        # 6. Barra Inferior com Checkboxes e Status
        self._build_bottom_bar(content)

    def _build_title_bar(self):
        title_bar = tk.Frame(self.container, bg="#18181c", height=34)
        title_bar.pack(fill="x", side="top")
        title_bar.pack_propagate(False)

        title_bar.bind("<Button-1>", self._start_drag)
        title_bar.bind("<B1-Motion>", self._do_drag)

        title_box = tk.Frame(title_bar, bg="#18181c")
        title_box.pack(side="left", padx=10)
        title_box.bind("<Button-1>", self._start_drag)
        title_box.bind("<B1-Motion>", self._do_drag)

        dot = tk.Label(title_box, text="●", fg="#38bdf8", bg="#18181c", font=("Segoe UI", 9))
        dot.pack(side="left", padx=(0, 5))
        
        lbl = tk.Label(title_box, text="Controle de Brilho & Luz Noturna", fg="#e4e4e7", bg="#18181c", font=("Segoe UI", 9, "bold"))
        lbl.pack(side="left")
        lbl.bind("<Button-1>", self._start_drag)
        lbl.bind("<B1-Motion>", self._do_drag)

        btn_box = tk.Frame(title_bar, bg="#18181c")
        btn_box.pack(side="right")

        btn_min = tk.Button(
            btn_box, text="—", bg="#18181c", fg="#a1a1aa", activebackground="#27272a", activeforeground="#ffffff",
            font=("Segoe UI", 8), bd=0, relief="flat", width=4, height=1, cursor="hand2", command=self.minimize_to_tray
        )
        btn_min.pack(side="left")

        btn_close = tk.Button(
            btn_box, text="✕", bg="#18181c", fg="#a1a1aa", activebackground="#ef4444", activeforeground="#ffffff",
            font=("Segoe UI", 8), bd=0, relief="flat", width=4, height=1, cursor="hand2", command=self._ask_close_or_minimize
        )
        btn_close.pack(side="left")

    def _start_drag(self, event):
        self._drag_start_x = event.x
        self._drag_start_y = event.y

    def _do_drag(self, event):
        x = self.root.winfo_x() + (event.x - self._drag_start_x)
        y = self.root.winfo_y() + (event.y - self._drag_start_y)
        self.root.geometry(f"+{x}+{y}")

    def _build_auto_schedule_card(self, parent):
        card = ttk.Frame(parent, style="Card.TFrame", padding="8 8 8 8")
        card.pack(fill="x", pady=(0, 6))

        top_row = ttk.Frame(card, style="Card.TFrame")
        top_row.pack(fill="x")

        chk_auto = ttk.Checkbutton(
            top_row,
            text="⏰  Alternar automaticamente ao anoitecer",
            variable=self.auto_schedule_var,
            style="Card.TCheckbutton",
            command=self._on_toggle_auto_schedule
        )
        chk_auto.pack(side="left")

        self.auto_badge_lbl = ttk.Label(
            top_row,
            text="ATIVO",
            style="Card.TLabel",
            font=("Segoe UI", 8, "bold"),
            foreground="#10b981" if self.auto_schedule_var.get() else "#71717a"
        )
        self.auto_badge_lbl.pack(side="right")

        # Linha explicativa dos horarios
        self.auto_schedule_info_lbl = ttk.Label(
            card,
            text="19h: 75%  •  22h: 45%  •  00h: 20%  •  01h: 5%",
            style="CardMuted.TLabel",
            font=("Segoe UI", 8)
        )
        self.auto_schedule_info_lbl.pack(anchor="w", pady=(2, 0))

        # Status do slot atual / proximo
        self.auto_next_lbl = ttk.Label(
            card,
            text="Calculando próximo horário...",
            style="Highlight.TLabel"
        )
        self.auto_next_lbl.pack(anchor="w", pady=(1, 0))

    def _build_brightness_card(self, parent):
        card = ttk.Frame(parent, style="Card.TFrame", padding="8 8 8 8")
        card.pack(fill="x", pady=(0, 6))

        header = ttk.Frame(card, style="Card.TFrame")
        header.pack(fill="x")

        ttk.Label(header, text="☀️  BRILHO DO MONITOR (DDC/CI)", style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.brightness_pct_lbl = ttk.Label(header, text="75%", style="Card.TLabel", font=("Segoe UI", 15, "bold"), foreground="#38bdf8")
        self.brightness_pct_lbl.pack(side="right")

        self.bright_slider = ttk.Scale(
            card, from_=0, to=100, orient="horizontal",
            variable=self.brightness_var,
            command=self._on_brightness_move,
            style="Brightness.Horizontal.TScale"
        )
        self.bright_slider.pack(fill="x", pady=(5, 2))

        leg = ttk.Frame(card, style="Card.TFrame")
        leg.pack(fill="x")
        ttk.Label(leg, text="0% Mínimo", style="CardMuted.TLabel").pack(side="left")
        ttk.Label(leg, text="100% Máximo", style="CardMuted.TLabel").pack(side="right")

    def _build_warmth_card(self, parent):
        card = ttk.Frame(parent, style="Card.TFrame", padding="8 8 8 8")
        card.pack(fill="x", pady=(0, 6))

        header = ttk.Frame(card, style="Card.TFrame")
        header.pack(fill="x")

        ttk.Label(header, text="🌙  ANTI LUZ AZUL / CALOR (HARDWARE)", style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.warmth_pct_lbl = ttk.Label(header, text="0%", style="Card.TLabel", font=("Segoe UI", 15, "bold"), foreground="#f59e0b")
        self.warmth_pct_lbl.pack(side="right")

        self.warmth_slider = ttk.Scale(
            card, from_=0, to=100, orient="horizontal",
            variable=self.warmth_var,
            command=self._on_warmth_move,
            style="Warmth.Horizontal.TScale"
        )
        self.warmth_slider.pack(fill="x", pady=(5, 2))

        leg = ttk.Frame(card, style="Card.TFrame")
        leg.pack(fill="x")
        ttk.Label(leg, text="Neutro (Frio)", style="CardMuted.TLabel").pack(side="left")
        ttk.Label(leg, text="Âmbar Noturno (Quente)", style="CardMuted.TLabel").pack(side="right")

        btns_row = ttk.Frame(card, style="Card.TFrame")
        btns_row.pack(fill="x", pady=(5, 0))

        warm_presets = [
            ("Neutro", 0),
            ("Suave (30%)", 30),
            ("Médio (60%)", 60),
            ("Intenso (85%)", 85)
        ]
        for i, (name, val) in enumerate(warm_presets):
            b = tk.Button(
                btns_row, text=name, bg="#27272f", fg="#e4e4e7",
                activebackground="#f59e0b", activeforeground="#000000",
                font=("Segoe UI", 8), relief="flat", bd=0, cursor="hand2",
                command=lambda v=val: self.set_warmth(v)
            )
            b.grid(row=0, column=i, padx=2, sticky="nsew")
            btns_row.grid_columnconfigure(i, weight=1)

    def _build_presets_section(self, parent):
        ttk.Label(parent, text="MODOS PRÉ-DEFINIDOS", font=("Segoe UI", 8, "bold"), foreground="#71717a").pack(anchor="w", pady=(0, 2))

        presets_frame = ttk.Frame(parent, style="Main.TFrame")
        presets_frame.pack(fill="x", pady=(0, 6))

        presets = [
            ("☀️ 100%", "Dia", 100, 0),
            ("💻 75%", "19h", 75, 0),
            ("📖 45%", "22h", 45, 35),
            ("🌙 20%", "00h", 20, 70),
            ("🌑 5%", "01h", 5, 85),
        ]

        for i, (icon_text, sub, b_val, w_val) in enumerate(presets):
            btn = tk.Button(
                presets_frame,
                text=f"{icon_text}\n{sub}",
                bg="#1c1c21",
                fg="#f4f4f5",
                activebackground="#38bdf8",
                activeforeground="#000000",
                font=("Segoe UI", 8, "bold"),
                relief="flat",
                bd=0,
                cursor="hand2",
                command=lambda b=b_val, w=w_val: self.set_combined(b, w)
            )
            btn.grid(row=0, column=i, padx=2, sticky="nsew")
            presets_frame.grid_columnconfigure(i, weight=1)

    def _build_bottom_bar(self, parent):
        bottom_frame = ttk.Frame(parent, style="Main.TFrame")
        bottom_frame.pack(fill="x", side="bottom")

        chk_autostart = ttk.Checkbutton(
            bottom_frame,
            text="Iniciar com o Windows",
            variable=self.autostart_var,
            command=self._on_toggle_autostart
        )
        chk_autostart.pack(side="left")

        chk_top = ttk.Checkbutton(
            bottom_frame,
            text="Fixar no Topo",
            variable=self.always_on_top_var,
            command=self._toggle_always_on_top
        )
        chk_top.pack(side="right")

        self.status_lbl = ttk.Label(parent, text="✓ Hardware DDC/CI ativo", foreground="#10b981", font=("Segoe UI", 8))
        self.status_lbl.pack(side="bottom", fill="x", pady=(0, 4))

    def _setup_tray(self):
        callbacks = {
            'show': lambda: self.root.after(0, self.restore_from_tray),
            'combined': lambda b, w: self.root.after(0, lambda: self.set_combined(b, w)),
            'toggle_warmth': lambda: self.root.after(0, self.toggle_warmth),
            'toggle_auto_schedule': lambda: self.root.after(0, self._toggle_auto_schedule_from_tray),
            'exit': lambda: self.root.after(0, self.exit_app)
        }
        self.tray = TrayManager(callbacks, lambda: self.auto_schedule_var.get())
        self.tray.start()

    def _detect_monitors(self):
        try:
            monitors = self.engine.get_physical_monitors()
            total = len(monitors)
            if total > 0:
                self.status_lbl.config(
                    text=f"✓ {total} tela(s) | Hardware DDC/CI ativo",
                    foreground="#10b981"
                )
        except Exception:
            pass

    def _check_schedule_loop(self, force_first_run: bool = False):
        """Verifica o slot de horario a cada 15 segundos e aplica se houver transicao."""
        is_auto = self.auto_schedule_var.get()
        slot = AutoScheduler.get_slot_for_time()

        if is_auto:
            self.auto_badge_lbl.config(text="ATIVO", foreground="#10b981")
            self.auto_next_lbl.config(
                text=f"Atual: {slot['name']}  •  Próximo: {slot['next_change']}",
                foreground="#38bdf8"
            )

            # Aplica mudanca se o slot mudou ou se for a primeira execucao
            if force_first_run or (slot["id"] != self._last_applied_slot_id):
                self._last_applied_slot_id = slot["id"]
                self.set_combined(slot["brightness"], slot["warmth"])
        else:
            self.auto_badge_lbl.config(text="DESATIVADO", foreground="#71717a")
            self.auto_next_lbl.config(
                text="Modo manual ativo (agendamento pausado)",
                foreground="#71717a"
            )

        # Reagenda para checar a cada 15 segundos
        self.root.after(15000, self._check_schedule_loop)

    def _on_toggle_auto_schedule(self):
        enabled = self.auto_schedule_var.get()
        self.config["auto_schedule"] = enabled
        save_config(self.config)
        
        if enabled:
            # Forca aplicacao do slot correspondente ao horario atual
            self._check_schedule_loop(force_first_run=True)
        else:
            self.auto_badge_lbl.config(text="DESATIVADO", foreground="#71717a")
            self.auto_next_lbl.config(
                text="Modo manual ativo (agendamento pausado)",
                foreground="#71717a"
            )

    def _toggle_auto_schedule_from_tray(self):
        cur = self.auto_schedule_var.get()
        self.auto_schedule_var.set(not cur)
        self._on_toggle_auto_schedule()

    def _on_brightness_move(self, val):
        percent = int(float(val))
        self.brightness_pct_lbl.config(text=f"{percent}%")
        self._schedule_brightness(percent)

    def _on_warmth_move(self, val):
        percent = int(float(val))
        self.warmth_pct_lbl.config(text=f"{percent}%")
        self._schedule_warmth(percent)

    def _schedule_brightness(self, percent: int):
        if self._bright_debounce_job:
            self.root.after_cancel(self._bright_debounce_job)
        self._bright_debounce_job = self.root.after(150, lambda: self._apply_brightness_hw(percent))

    def _schedule_warmth(self, percent: int):
        if self._warmth_debounce_job:
            self.root.after_cancel(self._warmth_debounce_job)
        self._warmth_debounce_job = self.root.after(150, lambda: self._apply_warmth_hw(percent))

    def _apply_brightness_hw(self, percent: int):
        self._bright_debounce_job = None
        threading.Thread(target=self.engine.set_hardware_brightness, args=(percent,), daemon=True).start()

    def _apply_warmth_hw(self, percent: int):
        self._warmth_debounce_job = None
        threading.Thread(target=self.engine.set_color_warmth, args=(percent,), daemon=True).start()

    def set_warmth(self, val: int):
        self.warmth_var.set(val)
        self.warmth_pct_lbl.config(text=f"{val}%")
        self._schedule_warmth(val)

    def toggle_warmth(self):
        cur = self.warmth_var.get()
        new_v = 0 if cur > 0 else 60
        self.set_warmth(new_v)

    def set_combined(self, b_val: int, w_val: int):
        self.brightness_var.set(b_val)
        self.warmth_var.set(w_val)
        self.brightness_pct_lbl.config(text=f"{b_val}%")
        self.warmth_pct_lbl.config(text=f"{w_val}%")
        self._schedule_brightness(b_val)
        self._schedule_warmth(w_val)

    def _on_toggle_autostart(self):
        enabled = self.autostart_var.get()
        set_autostart(enabled)

    def _toggle_always_on_top(self):
        val = self.always_on_top_var.get()
        self.root.attributes("-topmost", val)
        self.config["always_on_top"] = val
        save_config(self.config)

    def _ask_close_or_minimize(self):
        dialog = tk.Toplevel(self.root)
        dialog.overrideredirect(True)
        dialog.configure(bg="#27272a")

        dw, dh = 320, 160
        rx = self.root.winfo_x() + (self.width - dw) // 2
        ry = self.root.winfo_y() + (self.height - dh) // 2
        dialog.geometry(f"{dw}x{dh}+{rx}+{ry}")
        dialog.attributes("-topmost", True)
        dialog.grab_set()

        box = tk.Frame(dialog, bg="#18181b", bd=1, relief="solid")
        box.pack(fill="both", expand=True, padx=1, pady=1)

        tk.Label(box, text="Fechar aplicativo?", fg="#ffffff", bg="#18181b", font=("Segoe UI", 11, "bold")).pack(pady=(16, 4))
        tk.Label(box, text="Deseja minimizar para a bandeja\nou encerrar totalmente?", fg="#a1a1aa", bg="#18181b", font=("Segoe UI", 9)).pack(pady=(0, 16))

        btn_row = tk.Frame(box, bg="#18181b")
        btn_row.pack(fill="x", padx=16, pady=(0, 12))

        def on_minimize():
            dialog.destroy()
            self.minimize_to_tray()

        def on_close_app():
            dialog.destroy()
            self.exit_app()

        def on_cancel():
            dialog.destroy()

        btn_min = tk.Button(btn_row, text="Minimizar", bg="#38bdf8", fg="#000000", font=("Segoe UI", 9, "bold"), relief="flat", bd=0, cursor="hand2", width=9, height=1, command=on_minimize)
        btn_min.pack(side="left", padx=2)

        btn_exit = tk.Button(btn_row, text="Fechar", bg="#ef4444", fg="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat", bd=0, cursor="hand2", width=9, height=1, command=on_close_app)
        btn_exit.pack(side="left", padx=2)

        btn_canc = tk.Button(btn_row, text="Cancelar", bg="#27272a", fg="#d4d4d8", font=("Segoe UI", 9), relief="flat", bd=0, cursor="hand2", width=9, height=1, command=on_cancel)
        btn_canc.pack(side="left", padx=2)

    def minimize_to_tray(self):
        self.root.withdraw()

    def restore_from_tray(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def exit_app(self):
        try:
            self.engine.restore_all()
            if hasattr(self, 'tray'):
                self.tray.stop()
            self.root.destroy()
        except Exception:
            pass

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernFramelessApp(root)
    root.mainloop()
