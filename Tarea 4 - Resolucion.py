# Tarea 4: Superposición de ondas
# Estudiante: Orlando Ismael Benavides Renault
# Carnet: C11025

import math
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk
import random

v = 346.0          
T_TOTAL_BASE = 5.0
N_FRAMES = 100

state = {
    "A1": 8e-8, "A2": 6e-8, "A3": 4e-8,
    "f1": 220.0, "f2": 330.0, "f3": 440.0,
    "phi1": 0.0, "phi2": 0.0, "phi3": 0.0,
    "speed": 1.0,
    "t": 0.0,
    "paused": False,
    "ymax": 1.2e-7, 
}

def omega(f): return 2.0 * math.pi * f
def k_from_f(f): return 2.0 * math.pi / (v / f if f > 0 else 1.0)

def build_space(f1):
    lam1 = v / (f1 if f1 > 0 else 1.0)
    x = np.linspace(0, 10 * lam1, 900)
    return x

x = build_space(state["f1"])

def y_onda(A, k, w, phi, x, t):
    return A * np.cos(k * x - w * t + phi)

def frame_data(t, x, st=state):
    f1, f2, f3 = st["f1"], st["f2"], st["f3"]
    A1, A2, A3 = st["A1"], st["A2"], st["A3"]
    phi1, phi2, phi3 = st["phi1"], st["phi2"], st["phi3"]

    k1, k2, k3 = k_from_f(f1), k_from_f(f2), k_from_f(f3)
    w1, w2, w3 = omega(f1), omega(f2), omega(f3)

    y1 = y_onda(A1, k1, w1, phi1, x, t)
    y2 = y_onda(A2, k2, w2, phi2, x, t)
    y3 = y_onda(A3, k3, w3, phi3, x, t)
    return (y1, y2, y3, y1 + y2 + y3), (k1, k2, k3, w1, w2, w3)

def compute_dt():
    return T_TOTAL_BASE / N_FRAMES

root = tk.Tk()
root.title("Sobreposición de 3 ondas — Panel interactivo (Tk)")
root.geometry("1280x800")

root.grid_rowconfigure(0, weight=4)
root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=3)
root.grid_columnconfigure(1, weight=1)

fig = Figure(figsize=(6, 4), dpi=100)
ax = fig.add_subplot(111)
(line1,) = ax.plot([], [], lw=1.2, alpha=0.5, label="Onda 1")
(line2,) = ax.plot([], [], lw=1.2, alpha=0.5, label="Onda 2")
(line3,) = ax.plot([], [], lw=1.2, alpha=0.5, label="Onda 3")
(line_total,) = ax.plot([], [], lw=2.0, label="Suma (sobreposición)")
ax.set_title("Ondas", pad=10)
ax.set_xlabel("Posición x (m)")
ax.set_ylabel("Desplazamiento (m)")
ax.legend(loc="upper right", fontsize=9)
ax.set_xlim(x[0], x[-1])
ax.set_ylim(-state["ymax"], state["ymax"])

canvas = FigureCanvasTkAgg(fig, master=root)
canvas_widget = canvas.get_tk_widget()
canvas_widget.grid(row=0, column=0, sticky="nsew", padx=(8, 4), pady=(8, 4))

bottom = ttk.Frame(root)
bottom.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8, pady=(0, 8))
bottom.grid_columnconfigure((0, 1, 2), weight=1)

ttitle = ttk.Label(bottom, text="Fórmulas y datos numéricos de cada onda",
                   font=("Segoe UI", 11, "bold"))
ttitle.grid(row=0, column=0, columnspan=3, pady=(6, 2))

o1_txt = tk.Text(bottom, height=5, width=1, font=("Consolas", 9))
o2_txt = tk.Text(bottom, height=5, width=1, font=("Consolas", 9))
o3_txt = tk.Text(bottom, height=5, width=1, font=("Consolas", 9))
for i, tbox in enumerate((o1_txt, o2_txt, o3_txt)):
    tbox.grid(row=1, column=i, sticky="nsew", padx=6, pady=(0, 6))
    tbox.configure(state="disabled")

status_lbl = ttk.Label(bottom, text="", font=("Consolas", 10))
status_lbl.grid(row=2, column=0, columnspan=3, sticky="w", padx=6, pady=(0, 6))

right_container = ttk.Frame(root)
right_container.grid(row=0, column=1, sticky="nsew", padx=(4, 8), pady=(8, 4))
right_container.grid_rowconfigure(0, weight=1)
right_container.grid_columnconfigure(0, weight=1)

param_canvas = tk.Canvas(right_container, highlightthickness=0)
param_scroll = ttk.Scrollbar(right_container, orient="vertical",
                             command=param_canvas.yview)
param_frame = ttk.Frame(param_canvas)

param_canvas.configure(yscrollcommand=param_scroll.set)
param_canvas.grid(row=0, column=0, sticky="nsew")
param_scroll.grid(row=0, column=1, sticky="ns")

param_window = param_canvas.create_window((0, 0), window=param_frame, anchor="nw")

def _on_frame_configure(_):
    param_canvas.configure(scrollregion=param_canvas.bbox("all"))
    param_canvas.itemconfig(param_window, width=param_canvas.winfo_width())
param_frame.bind("<Configure>", _on_frame_configure)
param_canvas.bind("<Configure>", _on_frame_configure)

def add_section_title(text):
    lbl = ttk.Label(param_frame, text=text, font=("Segoe UI", 11, "bold"))
    lbl.pack(fill="x", padx=8, pady=(8, 2))

def add_slider_row(label, from_, to, init, fmt="{:.2f}"):
    row = ttk.Frame(param_frame)
    row.pack(fill="x", padx=8, pady=6)
    lbl = ttk.Label(row, text=label)
    lbl.pack(side="left")
    var = tk.DoubleVar(value=init)
    scale = ttk.Scale(row, from_=from_, to=to, orient="horizontal", variable=var)
    scale.pack(side="left", fill="x", expand=True, padx=6)
    val_lbl = ttk.Label(row, width=10, anchor="e")
    val_lbl.pack(side="right")
    def on_change(_evt=None):
        val_lbl.config(text=fmt.format(var.get()))
    scale.bind("<B1-Motion>", on_change)
    scale.bind("<ButtonRelease-1>", on_change)
    on_change()
    return var, on_change, scale

def add_buttons_row(labels_and_cmds):
    row = ttk.Frame(param_frame)
    row.pack(fill="x", padx=8, pady=10)
    for i, (text, cmd) in enumerate(labels_and_cmds):
        b = ttk.Button(row, text=text, command=cmd)
        padl = 0 if i == 0 else 6
        padr = 0 if i == len(labels_and_cmds) - 1 else 6
        b.pack(side="left", expand=True, fill="x", padx=(padl, padr))

add_section_title("Amplitudes (m)")
A1_var, _, _ = add_slider_row("A1", 1e-8, 1e-7, state["A1"], "{:.2e}")
A2_var, _, _ = add_slider_row("A2", 1e-8, 1e-7, state["A2"], "{:.2e}")
A3_var, _, _ = add_slider_row("A3", 1e-8, 1e-7, state["A3"], "{:.2e}")

add_section_title("Frecuencias (Hz)")
f1_var, _, _ = add_slider_row("f1", 20.0, 3000.0, state["f1"], "{:.1f}")
f2_var, _, _ = add_slider_row("f2", 20.0, 3000.0, state["f2"], "{:.1f}")
f3_var, _, _ = add_slider_row("f3", 20.0, 3000.0, state["f3"], "{:.1f}")

add_section_title("Tiempo y velocidad")
speed_var, _, _ = add_slider_row("Velocidad (×)", 0.0, 4.0, state["speed"], "{:.2f}")
t_var, _, _     = add_slider_row("t (s)", 0.0, T_TOTAL_BASE, state["t"], "{:.2f}")

add_section_title("Zoom vertical")
ymax_var, _, _ = add_slider_row("Rango Y (± m)", 1e-8, 2e-7, state["ymax"], "{:.2e}")

def toggle_pause():
    state["paused"] = not state["paused"]

def random_data():
    """Parámetros aleatorios dentro de rangos válidos."""
    A1_var.set(random.uniform(1e-8, 1e-7))
    A2_var.set(random.uniform(1e-8, 1e-7))
    A3_var.set(random.uniform(1e-8, 1e-7))
    f1_var.set(random.uniform(20.0, 3000.0))
    f2_var.set(random.uniform(20.0, 3000.0))
    f3_var.set(random.uniform(20.0, 3000.0))
    state["phi1"], state["phi2"], state["phi3"] = [random.uniform(0, 2*math.pi) for _ in range(3)]
    speed_var.set(random.uniform(0.5, 2.0))
    ymax_var.set(random.uniform(5e-8, 2e-7))
    reset_time()

def reset_time():
    state["t"] = 0.0
    t_var.set(0.0)
    update_info_boxes()
    canvas.draw_idle()

add_buttons_row([
    ("Pausar / Reanudar", toggle_pause),
    ("Parámetros aleatorios", random_data),
])

def refresh_state_from_ui():
    prev_f1 = state["f1"]
    state["A1"], state["A2"], state["A3"] = A1_var.get(), A2_var.get(), A3_var.get()
    state["f1"], state["f2"], state["f3"] = f1_var.get(), f2_var.get(), f3_var.get()
    state["speed"], state["t"]            = speed_var.get(), t_var.get()
    state["ymax"] = ymax_var.get()

    # Rehacer dominio si cambia f1
    if abs(state["f1"] - prev_f1) > 1e-12:
        global x
        x = build_space(state["f1"])

    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(-state["ymax"], state["ymax"])

def update_info_boxes():
    f1, f2, f3 = state["f1"], state["f2"], state["f3"]
    A1, A2, A3 = state["A1"], state["A2"], state["A3"]
    k1, k2, k3 = k_from_f(f1), k_from_f(f2), k_from_f(f3)
    w1, w2, w3 = omega(f1), omega(f2), omega(f3)
    lam1, lam2, lam3 = v / f1, v / f2, v / f3
    T1, T2, T3 = 1 / f1, 1 / f2, 1 / f3

    def set_text(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    set_text(o1_txt,
             f"Onda 1: y1 = A1 cos(k1 x - ω1 t + φ1)\n"
             f"A1 = {A1:.2e} m\nk1 = {k1:.3e} 1/m   ω1 = {w1:.3e} rad/s\n"
             f"λ1 = {lam1:.3e} m   T1 = {T1:.4f} s")

    set_text(o2_txt,
             f"Onda 2: y2 = A2 cos(k2 x - ω2 t + φ2)\n"
             f"A2 = {A2:.2e} m\nk2 = {k2:.3e} 1/m   ω2 = {w2:.3e} rad/s\n"
             f"λ2 = {lam2:.3e} m   T2 = {T2:.4f} s")

    set_text(o3_txt,
             f"Onda 3: y3 = A3 cos(k3 x - ω3 t + φ3)\n"
             f"A3 = {A3:.2e} m\nk3 = {k3:.3e} 1/m   ω3 = {w3:.3e} rad/s\n"
             f"λ3 = {lam3:.3e} m   T3 = {T3:.4f} s")

    status_lbl.configure(
        text=f"t = {state['t']:.3f} s   speed× = {state['speed']:.2f}   Y± = {state['ymax']:.2e} m"
    )

def init_anim():
    for l in (line1, line2, line3, line_total):
        l.set_data([], [])
    update_info_boxes()
    return line1, line2, line3, line_total

def update_anim(_):
    refresh_state_from_ui()

    if not state["paused"]:
        state["t"] += compute_dt() * max(state["speed"], 0.0)
        t_var.set(state["t"])

    (y1, y2, y3, ytot), _ = frame_data(state["t"], x, state)

    line1.set_data(x, y1); line1.set_alpha(0.5)
    line2.set_data(x, y2); line2.set_alpha(0.5)
    line3.set_data(x, y3); line3.set_alpha(0.5)
    line_total.set_data(x, ytot)

    update_info_boxes()
    canvas.draw_idle()
    return line1, line2, line3, line_total

anim = FuncAnimation(fig, update_anim, init_func=init_anim,
                     frames=N_FRAMES, interval=50, blit=False)

def on_space(_evt):
    toggle_pause()
root.bind("<space>", on_space)

root.mainloop()
