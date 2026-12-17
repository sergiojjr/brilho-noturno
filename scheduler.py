from datetime import datetime, time
import json
import os

CONFIG_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "ControleBrilho")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

def load_config() -> dict:
    defaults = {
        "auto_schedule": True,
        "always_on_top": False
    }
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                defaults.update(data)
    except Exception:
        pass
    return defaults

def save_config(config_data: dict):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=2)
    except Exception as e:
        print(f"Erro ao salvar configuracao: {e}")

class AutoScheduler:
    """
    Agendador automatico de modos por horario:
    - 05:40: 100% Brilho / 0% Calor (Dia)
    - 19:00: 75% Brilho / 0% Calor
    - 23:00: 45% Brilho / 35% Calor
    - 00:00: 20% Brilho / 70% Calor
    - 01:00: 5% Brilho / 85% Calor
    """

    @staticmethod
    def get_slot_for_time(now: datetime = None) -> dict:
        if now is None:
            now = datetime.now()
        
        t = now.time()

        # 01:00 as 05:39 -> 5%
        if time(1, 0) <= t < time(5, 40):
            return {
                "id": "madrugada",
                "name": "01h - Mínimo (5%)",
                "brightness": 5,
                "warmth": 85,
                "next_change": "05:40 (100%)"
            }
        # 05:40 as 18:59 -> 100% (Dia)
        elif time(5, 40) <= t < time(19, 0):
            return {
                "id": "dia",
                "name": "Dia Claro (100%)",
                "brightness": 100,
                "warmth": 0,
                "next_change": "19:00 (75%)"
            }
        # 19:00 as 22:59 -> 75%
        elif time(19, 0) <= t < time(23, 0):
            return {
                "id": "19h",
                "name": "19h - Padrão (75%)",
                "brightness": 75,
                "warmth": 0,
                "next_change": "23:00 (45%)"
            }
        # 23:00 as 23:59 -> 45%
        elif time(23, 0) <= t <= time(23, 59, 59):
            return {
                "id": "23h",
                "name": "23h - Leitura (45%)",
                "brightness": 45,
                "warmth": 35,
                "next_change": "00:00 (20%)"
            }
        # 00:00 as 00:59 -> 20%
        else: # time(0, 0) <= t < time(1, 0)
            return {
                "id": "00h",
                "name": "00h - Noturno (20%)",
                "brightness": 20,
                "warmth": 70,
                "next_change": "01:00 (5%)"
            }
