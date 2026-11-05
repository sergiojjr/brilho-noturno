import ctypes
from ctypes import wintypes
import threading
import atexit

user32 = ctypes.windll.user32
dxva2 = ctypes.windll.dxva2

# VCP Codes (VESA MCCS)
VCP_RED_GAIN = 0x16
VCP_GREEN_GAIN = 0x18
VCP_BLUE_GAIN = 0x1A

class PHYSICAL_MONITOR(ctypes.Structure):
    _fields_ = [
        ('hPhysicalMonitor', wintypes.HANDLE),
        ('szPhysicalMonitorDescription', wintypes.WCHAR * 128)
    ]

class BrightnessEngine:
    def __init__(self):
        self.lock = threading.Lock()
        self.default_rgb = {} # guarda os valores originais lidos do hardware
        self._init_defaults()
        atexit.register(self.restore_all)

    def _init_defaults(self):
        """Lê os valores de fábrica/atuais de RGB Gain para restaurar com perfeição."""
        def callback(hMonitor, hdcMonitor, lprcMonitor, dwData):
            num = wintypes.DWORD()
            if dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hMonitor, ctypes.byref(num)) and num.value > 0:
                phys_array = (PHYSICAL_MONITOR * num.value)()
                if dxva2.GetPhysicalMonitorsFromHMONITOR(hMonitor, num.value, phys_array):
                    for i in range(num.value):
                        hPhys = phys_array[i].hPhysicalMonitor
                        cur_b = wintypes.DWORD()
                        max_b = wintypes.DWORD()
                        vcp_type = wintypes.DWORD()
                        
                        # Salva Blue e Green padrão
                        if dxva2.GetVCPFeatureAndVCPFeatureReply(hPhys, VCP_BLUE_GAIN, ctypes.byref(vcp_type), ctypes.byref(cur_b), ctypes.byref(max_b)):
                            self.default_rgb[i] = {
                                'blue': cur_b.value if cur_b.value > 0 else 50,
                                'green': 50
                            }
                    dxva2.DestroyPhysicalMonitors(num.value, phys_array)
            return True

        MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
        with self.lock:
            user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(callback), 0)

    def get_physical_monitors(self):
        monitors_list = []

        def callback(hMonitor, hdcMonitor, lprcMonitor, dwData):
            num = wintypes.DWORD()
            if dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hMonitor, ctypes.byref(num)) and num.value > 0:
                phys_array = (PHYSICAL_MONITOR * num.value)()
                if dxva2.GetPhysicalMonitorsFromHMONITOR(hMonitor, num.value, phys_array):
                    for i in range(num.value):
                        desc = phys_array[i].szPhysicalMonitorDescription
                        hPhys = phys_array[i].hPhysicalMonitor
                        
                        min_b = wintypes.DWORD()
                        cur_b = wintypes.DWORD()
                        max_b = wintypes.DWORD()
                        supported = bool(dxva2.GetMonitorBrightness(hPhys, ctypes.byref(min_b), ctypes.byref(cur_b), ctypes.byref(max_b)))
                        
                        monitors_list.append({
                            'index': len(monitors_list) + 1,
                            'hMonitor': hMonitor,
                            'hPhys': hPhys,
                            'description': desc,
                            'supported': supported,
                            'current': cur_b.value if supported else 75
                        })
                    dxva2.DestroyPhysicalMonitors(num.value, phys_array)
            return True

        MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
        with self.lock:
            user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(callback), 0)
        return monitors_list

    def set_hardware_brightness(self, percent: int) -> int:
        """Ajusta o brilho da lâmpada física de 0 a 100."""
        percent = max(0, min(100, int(percent)))
        updated = 0

        def callback(hMonitor, hdcMonitor, lprcMonitor, dwData):
            nonlocal updated
            num = wintypes.DWORD()
            if dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hMonitor, ctypes.byref(num)) and num.value > 0:
                phys_array = (PHYSICAL_MONITOR * num.value)()
                if dxva2.GetPhysicalMonitorsFromHMONITOR(hMonitor, num.value, phys_array):
                    for i in range(num.value):
                        hPhys = phys_array[i].hPhysicalMonitor
                        if dxva2.SetMonitorBrightness(hPhys, percent):
                            updated += 1
                    dxva2.DestroyPhysicalMonitors(num.value, phys_array)
            return True

        MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
        with self.lock:
            user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(callback), 0)
            
        return updated

    def set_color_warmth(self, warmth_percent: int) -> int:
        """
        Ajusta a temperatura de cor (Anti Luz Azul) direto no hardware físico via VCP DDC/CI.
        warmth_percent: 0 (neutro/frio original) até 100 (máximo calor âmbar).
        """
        warmth = max(0, min(100, int(warmth_percent))) / 100.0
        updated = 0

        def callback(hMonitor, hdcMonitor, lprcMonitor, dwData):
            nonlocal updated
            num = wintypes.DWORD()
            if dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hMonitor, ctypes.byref(num)) and num.value > 0:
                phys_array = (PHYSICAL_MONITOR * num.value)()
                if dxva2.GetPhysicalMonitorsFromHMONITOR(hMonitor, num.value, phys_array):
                    for i in range(num.value):
                        hPhys = phys_array[i].hPhysicalMonitor
                        base_blue = self.default_rgb.get(i, {}).get('blue', 50)
                        base_green = self.default_rgb.get(i, {}).get('green', 50)

                        # Reduz o azul fisicamente de 50 até 10 (corte real da luz azul)
                        target_blue = int(base_blue - (warmth * (base_blue - 10)))
                        # Reduz o verde levemente de 50 até 42 para tom âmbar agradável
                        target_green = int(base_green - (warmth * (base_green - 42)))

                        # Envia comandos DDC/CI
                        ok_b = dxva2.SetVCPFeature(hPhys, VCP_BLUE_GAIN, target_blue)
                        ok_g = dxva2.SetVCPFeature(hPhys, VCP_GREEN_GAIN, target_green)
                        if ok_b or ok_g:
                            updated += 1
                    dxva2.DestroyPhysicalMonitors(num.value, phys_array)
            return True

        MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
        with self.lock:
            user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(callback), 0)

        return updated

    def restore_all(self):
        """Restaura o equilíbrio de cores original de fábrica do monitor ao sair."""
        def callback(hMonitor, hdcMonitor, lprcMonitor, dwData):
            num = wintypes.DWORD()
            if dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hMonitor, ctypes.byref(num)) and num.value > 0:
                phys_array = (PHYSICAL_MONITOR * num.value)()
                if dxva2.GetPhysicalMonitorsFromHMONITOR(hMonitor, num.value, phys_array):
                    for i in range(num.value):
                        hPhys = phys_array[i].hPhysicalMonitor
                        base_blue = self.default_rgb.get(i, {}).get('blue', 50)
                        base_green = self.default_rgb.get(i, {}).get('green', 50)
                        dxva2.SetVCPFeature(hPhys, VCP_BLUE_GAIN, base_blue)
                        dxva2.SetVCPFeature(hPhys, VCP_GREEN_GAIN, base_green)
                    dxva2.DestroyPhysicalMonitors(num.value, phys_array)
            return True

        MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
        with self.lock:
            user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(callback), 0)
