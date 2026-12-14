"""
Monitor de Hardware - protótipo
Requisitos:  pip install psutil
Opcional (temperatura):  pip install wmi
                         + LibreHardwareMonitor rodando como administrador
"""
import os
import platform
import sys
import time
import tkinter as tk
from collections import deque

import psutil

# ---------- Temperatura (opcional) ----------
try:
    import wmi
except Exception:
    wmi = None


def _conectar(namespace):
    try:
        return wmi.WMI(namespace=namespace) if wmi else None
    except Exception:
        return None


_lhm = _conectar("root\\LibreHardwareMonitor")   # LibreHardwareMonitor
_ohm = _conectar("root\\OpenHardwareMonitor")    # OpenHardwareMonitor
_acpi = _conectar("root\\wmi")                   # sensor ACPI nativo do Windows


def _temp_monitor(conn):
    temps = []
    for s in conn.Sensor():
        if s.SensorType == "Temperature" and s.Identifier.startswith(("/intelcpu", "/amdcpu")):
            if "Package" in s.Name or "Tctl" in s.Name:
                return float(s.Value)
            temps.append(float(s.Value))
    return max(temps) if temps else None


def temperatura_cpu():
    """Retorna a temperatura da CPU em °C ou None se indisponível."""
    # 1) Libre/OpenHardwareMonitor (mais preciso)
    for conn in (_lhm, _ohm):
        if conn:
            try:
                t = _temp_monitor(conn)
                if t is not None:
                    return t
            except Exception:
                pass
    # 2) Sensor ACPI do Windows (não precisa instalar nada, mas nem todo PC tem)
    if _acpi:
        try:
            zonas = _acpi.MSAcpi_ThermalZoneTemperature()
            if zonas:
                return max(z.CurrentTemperature for z in zonas) / 10 - 273.15
        except Exception:
            pass
    return None


# ---------- Tema ----------
BG = "#1e1e2e"
CARD = "#2a2a3c"
TEXTO = "#e6e6f0"
SUAVE = "#8a8aa3"
TRILHA = "#3a3a50"
VERDE, AMARELO, VERMELHO = "#4ade80", "#facc15", "#f87171"
AZUL = "#60a5fa"


def cor_nivel(pct):
    if pct < 60:
        return VERDE
    if pct < 85:
        return AMARELO
    return VERMELHO


def fmt_bytes(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} PB"


# ---------- Widgets ----------
class Medidor(tk.Frame):
    """Título + valor + barra de progresso."""

    def __init__(self, master, titulo):
        super().__init__(master, bg=CARD, padx=14, pady=10)
        topo = tk.Frame(self, bg=CARD)
        topo.pack(fill="x")
        tk.Label(topo, text=titulo, bg=CARD, fg=SUAVE,
                 font=("Segoe UI", 10)).pack(side="left")
        self.valor = tk.Label(topo, text="--", bg=CARD, fg=TEXTO,
                              font=("Segoe UI", 12, "bold"))
        self.valor.pack(side="right")
        self.barra = tk.Canvas(self, height=10, bg=TRILHA, highlightthickness=0)
        self.barra.pack(fill="x", pady=(6, 2))
        self.detalhe = tk.Label(self, text="", bg=CARD, fg=SUAVE,
                                font=("Segoe UI", 9), anchor="w")
        self.detalhe.pack(fill="x")

    def atualizar(self, pct, texto_valor, detalhe=""):
        self.valor.config(text=texto_valor)
        self.detalhe.config(text=detalhe)
        self.barra.update_idletasks()
        w = self.barra.winfo_width()
        self.barra.delete("all")
        self.barra.create_rectangle(0, 0, w * min(pct, 100) / 100, 10,
                                    fill=cor_nivel(pct), outline="")


class Grafico(tk.Frame):
    """Histórico de uso da CPU (últimos 60 segundos)."""

    def __init__(self, master, pontos=60):
        super().__init__(master, bg=CARD, padx=14, pady=10)
        tk.Label(self, text="CPU - últimos 60 s", bg=CARD, fg=SUAVE,
                 font=("Segoe UI", 10)).pack(anchor="w")
        self.canvas = tk.Canvas(self, height=90, bg=BG, highlightthickness=0)
        self.canvas.pack(fill="x", pady=(6, 0))
        self.hist = deque([0] * pontos, maxlen=pontos)

    def adicionar(self, pct):
        self.hist.append(pct)
        c = self.canvas
        c.update_idletasks()
        w, h = c.winfo_width(), c.winfo_height()
        c.delete("all")
        for y in (0.25, 0.5, 0.75):
            c.create_line(0, h * y, w, h * y, fill=TRILHA)
        passo = w / (len(self.hist) - 1)
        pts = []
        for i, v in enumerate(self.hist):
            pts += [i * passo, h - (v / 100) * (h - 4) - 2]
        c.create_line(*pts, fill=AZUL, width=2, smooth=True)


# ---------- App ----------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Monitor de Hardware")
        self.configure(bg=BG)
        self.geometry("460x720")
        self.minsize(420, 640)

        # Ícone da janela (funciona rodando pelo VS Code e dentro do .exe)
        try:
            base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            self.iconbitmap(os.path.join(base, "icone.ico"))
        except Exception:
            pass

        # Cabeçalho + opção "sempre no topo"
        topo = tk.Frame(self, bg=BG)
        topo.pack(fill="x", padx=16, pady=(14, 0))
        tk.Label(topo, text="Monitor de Hardware", bg=BG, fg=TEXTO,
                 font=("Segoe UI", 16, "bold")).pack(side="left")
        self.no_topo = tk.BooleanVar(value=False)
        tk.Checkbutton(topo, text="Sempre no topo", variable=self.no_topo,
                       command=lambda: self.attributes("-topmost", self.no_topo.get()),
                       bg=BG, fg=SUAVE, selectcolor=CARD, activebackground=BG,
                       activeforeground=TEXTO, font=("Segoe UI", 9),
                       bd=0, highlightthickness=0).pack(side="right")
        tk.Label(self, text=f"{platform.processor()[:55]}", bg=BG, fg=SUAVE,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 8))

        self.cpu = Medidor(self, "CPU")
        self.temp = Medidor(self, "Temperatura da CPU")
        self.ram = Medidor(self, "Memória RAM")
        self.disco = Medidor(self, "Disco C:")
        self.grafico = Grafico(self)
        self.rede = tk.Label(self, bg=CARD, fg=TEXTO, font=("Segoe UI", 10),
                             anchor="w", justify="left", padx=14, pady=10)
        self.sistema = tk.Label(self, bg=BG, fg=SUAVE, font=("Segoe UI", 9))

        for w in (self.cpu, self.temp, self.ram, self.disco, self.grafico):
            w.pack(fill="x", padx=16, pady=4)
        self.rede.pack(fill="x", padx=16, pady=4)
        self.sistema.pack(pady=8)

        self._rede_ant = psutil.net_io_counters()
        self._t_ant = time.time()
        psutil.cpu_percent()  # primeira leitura "descarta"
        self.atualizar()

    def atualizar(self):
        # CPU
        uso = psutil.cpu_percent()
        freq = psutil.cpu_freq()
        nucleos = f"{psutil.cpu_count(logical=False)} núcleos / {psutil.cpu_count()} threads"
        det = nucleos + (f"  •  {freq.current / 1000:.2f} GHz" if freq else "")
        self.cpu.atualizar(uso, f"{uso:.0f}%", det)
        self.grafico.adicionar(uso)

        # Temperatura
        t = temperatura_cpu()
        if t is None:
            self.temp.atualizar(0, "N/D", "Sensor indisponível (rode como administrador)")
        else:
            # barra: 30 °C = 0%, 100 °C = 100%
            self.temp.atualizar((t - 30) / 70 * 100, f"{t:.0f} °C")

        # RAM
        m = psutil.virtual_memory()
        self.ram.atualizar(m.percent, f"{m.percent:.0f}%",
                           f"{fmt_bytes(m.used)} de {fmt_bytes(m.total)}")

        # Disco
        try:
            d = psutil.disk_usage("C:\\")
            self.disco.atualizar(d.percent, f"{d.percent:.0f}%",
                                 f"{fmt_bytes(d.used)} de {fmt_bytes(d.total)}")
        except Exception:
            self.disco.atualizar(0, "N/D")

        # Rede
        agora, rede = time.time(), psutil.net_io_counters()
        dt = max(agora - self._t_ant, 0.001)
        down = (rede.bytes_recv - self._rede_ant.bytes_recv) / dt
        up = (rede.bytes_sent - self._rede_ant.bytes_sent) / dt
        self._rede_ant, self._t_ant = rede, agora
        self.rede.config(text=f"Rede     ↓ {fmt_bytes(down)}/s     ↑ {fmt_bytes(up)}/s")

        # Uptime
        seg = int(time.time() - psutil.boot_time())
        self.sistema.config(
            text=f"{platform.system()} {platform.release()}  •  "
                 f"ligado há {seg // 3600}h {seg % 3600 // 60}min")

        self.after(1000, self.atualizar)


if __name__ == "__main__":
    App().mainloop()
