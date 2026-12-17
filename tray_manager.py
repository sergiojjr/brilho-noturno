import threading
import os
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item, Menu

def get_tray_icon_image():
    icon_path = os.path.join(os.path.dirname(__file__), "app_icon.ico")
    if os.path.exists(icon_path):
        try:
            return Image.open(icon_path)
        except Exception:
            pass
            
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((4, 4, 60, 60), fill="#1e1e24", outline="#38bdf8", width=3)
    draw.pieslice((12, 12, 52, 52), 45, 225, fill="#f59e0b")
    draw.pieslice((12, 12, 52, 52), 225, 45, fill="#38bdf8")
    draw.ellipse((26, 26, 38, 38), fill="#ffffff")
    return img

class TrayManager:
    def __init__(self, app_callbacks, get_auto_schedule_state):
        self.callbacks = app_callbacks
        self.get_auto_state = get_auto_schedule_state
        self.icon = None
        self._init_tray()

    def _init_tray(self):
        image = get_tray_icon_image()
        
        def auto_label(item):
            active = self.get_auto_state()
            return f"⏰ Modo Automático: {'Ligado' if active else 'Desligado'}"

        menu = Menu(
            item('🔆 Abrir Painel', self._on_show, default=True),
            Menu.SEPARATOR,
            item(auto_label, lambda: self._trigger('toggle_auto_schedule')),
            Menu.SEPARATOR,
            item('☀️ 100% Dia Claro (05:40)', lambda: self._trigger('combined', 100, 0)),
            item('💻 75% Padrão (19h)', lambda: self._trigger('combined', 75, 0)),
            item('📖 45% Leitura (23h)', lambda: self._trigger('combined', 45, 35)),
            item('🌙 20% Noturno (00h)', lambda: self._trigger('combined', 20, 70)),
            item('🌑 5% Mínimo (01h)', lambda: self._trigger('combined', 5, 85)),
            Menu.SEPARATOR,
            item('🛡️ Alternar Anti Luz Azul', lambda: self._trigger('toggle_warmth')),
            Menu.SEPARATOR,
            item('❌ Sair', self._on_exit)
        )
        self.icon = pystray.Icon("ControleBrilho", image, "Controle de Brilho & Luz Noturna", menu)

    def _trigger(self, action_name, *args):
        cb = self.callbacks.get(action_name)
        if cb:
            cb(*args)

    def _on_show(self, icon=None, item=None):
        show_cb = self.callbacks.get('show')
        if show_cb:
            show_cb()

    def _on_exit(self, icon=None, item=None):
        exit_cb = self.callbacks.get('exit')
        if exit_cb:
            exit_cb()
        if self.icon:
            self.icon.stop()

    def start(self):
        if self.icon:
            threading.Thread(target=self.icon.run, daemon=True).start()

    def stop(self):
        if self.icon:
            try:
                self.icon.stop()
            except Exception:
                pass
