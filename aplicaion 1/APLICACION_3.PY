import math
import tkinter as tk
from tkinter import messagebox, scrolledtext
from tkinter import ttk
import numpy as np

# ============================================================
# MÉTODOS DE OPTIMIZACIÓN (sin cambios)
# ============================================================

def interpolacion_cuadratica(f, x0, x1, x2, tol=1e-6, max_iter=100):
    f0, f1_val, f2 = f(x0), f(x1), f(x2)
    iteraciones = ""
    for iteracion in range(max_iter):
        N = ((x1 - x0)**2 * (f1_val - f2)) - ((x1 - x2)**2 * (f1_val - f0))
        D = ((x1 - x0) * (f1_val - f2)) - ((x1 - x2) * (f1_val - f0))
        if D == 0:
            messagebox.showerror("Error", "División por cero durante la interpolación")
            return None, ""
        x_min = x1 - 0.5 * (N / D)
        f_min = f(x_min)
        iteraciones += f"Iter {iteracion+1}: x_min={x_min}, f(x_min)={f_min}\n"
        puntos = sorted([(x0, f0), (x1, f1_val), (x2, f2), (x_min, f_min)], key=lambda p: p[0])
        idx_min = min(range(4), key=lambda i: puntos[i][1])
        if idx_min == 0:
            x0, f0 = puntos[0]
            x1, f1_val = puntos[1]
            x2, f2 = puntos[2]
        elif idx_min == 3:
            x0, f0 = puntos[1]
            x1, f1_val = puntos[2]
            x2, f2 = puntos[3]
        else:
            x0, f0 = puntos[idx_min - 1]
            x1, f1_val = puntos[idx_min]
            x2, f2 = puntos[idx_min + 1]
        if abs(x2 - x0) < tol:
            break
    return x_min, iteraciones


def seccion_aurea(f, a, b, tol=1e-6):
    phi = (math.sqrt(5) - 1) / 2
    x1 = b - phi * (b - a)
    x2 = a + phi * (b - a)
    f1, f2 = f(x1), f(x2)
    iteraciones = ""
    iteracion = 0
    while abs(b - a) > tol:
        iteracion += 1
        if f1 > f2:
            a = x1
            x1 = x2
            f1 = f2
            x2 = a + phi * (b - a)
            f2 = f(x2)
        else:
            b = x2
            x2 = x1
            f2 = f1
            x1 = b - phi * (b - a)
            f1 = f(x1)
        iteraciones += f"Iter {iteracion}: a={a}, b={b}, x1={x1}, x2={x2}, f1={f1}, f2={f2}\n"
    return (a+b)/2, iteraciones


# ============================================================
# INTERFAZ GRÁFICA (ESTILO MASCULINO / OSCURO)
# ============================================================

def mostrar_campos(event):
    metodo = combo_metodo.get()
    for widget in campos_frame.winfo_children():
        widget.grid_forget()
    if metodo == "Interpolación Cuadrática":
        tk.Label(campos_frame, text="x0:", bg="#1E1E1E", fg="#FFFFFF").grid(row=0, column=0, sticky="w")
        x0_entry.grid(row=0, column=1, sticky="ew")
        tk.Label(campos_frame, text="x1:", bg="#1E1E1E", fg="#FFFFFF").grid(row=1, column=0, sticky="w")
        x1_entry.grid(row=1, column=1, sticky="ew")
        tk.Label(campos_frame, text="x2:", bg="#1E1E1E", fg="#FFFFFF").grid(row=2, column=0, sticky="w")
        x2_entry.grid(row=2, column=1, sticky="ew")
        tk.Label(campos_frame, text="Tolerancia:", bg="#1E1E1E", fg="#FFFFFF").grid(row=3, column=0, sticky="w")
        tol_entry.grid(row=3, column=1, sticky="ew")
    elif metodo == "Sección Áurea":
        tk.Label(campos_frame, text="a:", bg="#1E1E1E", fg="#FFFFFF").grid(row=0, column=0, sticky="w")
        a_entry.grid(row=0, column=1, sticky="ew")
        tk.Label(campos_frame, text="b:", bg="#1E1E1E", fg="#FFFFFF").grid(row=1, column=0, sticky="w")
        x2_entry.grid(row=1, column=1, sticky="ew")
        tk.Label(campos_frame, text="Tolerancia:", bg="#1E1E1E", fg="#FFFFFF").grid(row=2, column=0, sticky="w")
        tol_entry.grid(row=2, column=1, sticky="ew")


def calcular():
    expr = funcion_entry.get()
    try:
        f = lambda x: eval(expr)
    except:
        messagebox.showerror("Error", "Función inválida")
        return
    metodo = combo_metodo.get()
    try:
        if metodo == "Interpolación Cuadrática":
            x0 = float(x0_entry.get())
            x1 = float(x1_entry.get())
            x2 = float(x2_entry.get())
            tol = float(tol_entry.get())
            minimo, iteraciones = interpolacion_cuadratica(f, x0, x1, x2, tol)
        elif metodo == "Sección Áurea":
            a = float(a_entry.get())
            b = float(x2_entry.get())
            tol = float(tol_entry.get())
            minimo, iteraciones = seccion_aurea(f, a, b, tol)
        else:
            messagebox.showerror("Error", "Seleccione un método")
            return
    except Exception as e:
        messagebox.showerror("Error", f"Datos inválidos: {e}")
        return

    if minimo is None:
        messagebox.showerror("Error", "No se pudo calcular el mínimo")
        return

    resultado_text.config(state='normal')
    resultado_text.delete(1.0, tk.END)
    resultado_text.insert(tk.END, f"Mínimo aproximado: x = {minimo}, f(x) = {f(minimo)}\n\n")
    resultado_text.insert(tk.END, iteraciones)
    resultado_text.config(state='disabled')


def limpiar():
    funcion_entry.delete(0, tk.END)
    x0_entry.delete(0, tk.END)
    x1_entry.delete(0, tk.END)
    x2_entry.delete(0, tk.END)
    a_entry.delete(0, tk.END)
    tol_entry.delete(0, tk.END)
    resultado_text.config(state='normal')
    resultado_text.delete(1.0, tk.END)
    resultado_text.config(state='disabled')


# ============================================================
# VENTANA PRINCIPAL (ESTILO MASCULINO / OSCURO)
# ============================================================

root = tk.Tk()
root.title("Optimización Unidimensional - Estilo Masculino")
root.geometry("800x600")
root.config(bg="#1E1E1E")  # fondo oscuro

# ---------- ESTILOS ----------
style = ttk.Style()
style.theme_use('clam')
style.configure('TCombobox', fieldbackground="#252526", background="#252526", foreground="#FFFFFF")
style.configure('TButton', background="#0078D7", foreground="#FFFFFF", borderwidth=1, relief="flat")
style.map('TButton', background=[('active', '#106ebe')])

# ---------- CABECERA ----------
tk.Label(root, text="Optimización Unidimensional", font=("Arial", 16, "bold"), bg="#1E1E1E", fg="#FFFFFF").pack(pady=10)

# ---------- ENTRADAS ----------
tk.Label(root, text="Ingrese f(x):", bg="#1E1E1E", fg="#FFFFFF").pack(pady=5)
funcion_entry = tk.Entry(root, width=60, bg="#252526", fg="#FFFFFF", insertbackground="white")
funcion_entry.pack(pady=5)

tk.Label(root, text="Seleccione el método:", bg="#1E1E1E", fg="#FFFFFF").pack(pady=5)
combo_metodo = ttk.Combobox(root, values=["Interpolación Cuadrática", "Sección Áurea"], state="readonly", width=40)
combo_metodo.pack(pady=5)
combo_metodo.bind("<<ComboboxSelected>>", mostrar_campos)

# ---------- FRAME DINÁMICO ----------
campos_frame = tk.Frame(root, bg="#1E1E1E")
campos_frame.pack(pady=10, fill="x", padx=20)
campos_frame.columnconfigure(1, weight=1)

x0_entry = tk.Entry(campos_frame)
x1_entry = tk.Entry(campos_frame)
x2_entry = tk.Entry(campos_frame)
a_entry = tk.Entry(campos_frame)
tol_entry = tk.Entry(campos_frame)

# ---------- BOTONES ----------
boton_frame = tk.Frame(root, bg="#1E1E1E")
boton_frame.pack(pady=10, fill="x", padx=20)
tk.Button(boton_frame, text="Calcular mínimo", command=calcular, bg="#0078D7", fg="white", relief="flat").grid(row=0, column=0, sticky="ew", padx=5)
tk.Button(boton_frame, text="Limpiar campos", command=limpiar, bg="#252526", fg="white", relief="flat").grid(row=0, column=1, sticky="ew", padx=5)

# ---------- ÁREA DE RESULTADOS ----------
tk.Label(root, text="Resultado:", bg="#1E1E1E", fg="#FFFFFF").pack(pady=5)
resultado_text = scrolledtext.ScrolledText(root, height=15, width=85, bg="#252526", fg="#FFFFFF", insertbackground="white", relief="flat", bd=2)
resultado_text.pack(pady=10, fill="both", expand=True, padx=20)
resultado_text.config(state='disabled')

root.mainloop()