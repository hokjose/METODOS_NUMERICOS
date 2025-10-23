import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np

# ============================================================
# MÉTODOS NUMÉRICOS (sin cambios)
# ============================================================

def cholesky_descomp(A):
    n = A.shape[0]
    L = np.zeros_like(A, dtype=float)
    for i in range(n):
        suma = np.dot(L[i, :i], L[i, :i])
        di = A[i, i] - suma
        if di <= 0:
            raise np.linalg.LinAlgError("La matriz no es definida positiva para Cholesky.")
        L[i, i] = np.sqrt(di)
        for j in range(i + 1, n):
            suma2 = np.dot(L[j, :i], L[i, :i])
            L[j, i] = (A[j, i] - suma2) / L[i, i]
    return L


def resolver_cholesky(A, b):
    L = cholesky_descomp(A)
    n = A.shape[0]
    y = np.zeros(n)
    for i in range(n):
        y[i] = (b[i] - np.dot(L[i, :i], y[:i])) / L[i, i]
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - np.dot(L[i + 1:, i], x[i + 1:])) / L[i, i]
    return x, L


def jacobi_iterativo(A, b, x0=None, tol=1e-6, maxit=100):
    n = A.shape[0]
    x = np.zeros(n) if x0 is None else x0.astype(float)
    D = np.diag(A)
    R = A - np.diagflat(D)
    for k in range(1, maxit + 1):
        x_new = (b - np.dot(R, x)) / D
        if np.linalg.norm(x_new - x, ord=np.inf) < tol:
            return x_new, k
        x = x_new
    return x, maxit


def gauss_seidel_iterativo(A, b, x0=None, tol=1e-6, maxit=100):
    n = A.shape[0]
    x = np.zeros(n) if x0 is None else x0.astype(float)
    for k in range(1, maxit + 1):
        x_old = x.copy()
        for i in range(n):
            suma1 = np.dot(A[i, :i], x[:i])
            suma2 = np.dot(A[i, i + 1:], x_old[i + 1:])
            x[i] = (b[i] - suma1 - suma2) / A[i, i]
        if np.linalg.norm(x - x_old, ord=np.inf) < tol:
            return x, k
    return x, maxit


def es_simetrica(A, tol=1e-10):
    return np.allclose(A, A.T, atol=tol)


def tiene_diagonal_dominante(A):
    n = A.shape[0]
    for i in range(n):
        if abs(A[i, i]) < np.sum(np.abs(A[i, :])) - abs(A[i, i]):
            return False
    return True


# ============================================================
# INTERFAZ GRÁFICA (ESTILO MASCULINO / OSCURO)
# ============================================================

def calcular():
    try:
        A = np.array(eval(entry_A.get()), dtype=float)
        b = np.array(eval(entry_b.get()), dtype=float)
        metodo = combo_metodo.get()

        if metodo == "Cholesky":
            if not es_simetrica(A):
                messagebox.showwarning("Cholesky", "La matriz A no es simétrica.")
                return
            x, L = resolver_cholesky(A, b)
            descripcion = "Método: Cholesky\nFactoriza A = L·L^T y resuelve con sustitución."
            detalle = f"Matriz L:\n{np.array2string(L, precision=4)}\n"

        elif metodo == "Jacobi":
            if not tiene_diagonal_dominante(A):
                if not messagebox.askyesno("Advertencia - Jacobi", "La matriz NO es diagonal dominante.\n¿Desea continuar?"):
                    return
            tol = float(entry_tol.get())
            maxit = int(entry_maxit.get())
            x, k = jacobi_iterativo(A, b, tol=tol, maxit=maxit)
            descripcion = f"Método: Jacobi (iterativo)\nTolerancia = {tol}, iteraciones máximas = {maxit}."
            detalle = f"Iteraciones usadas: {k}\n"

        elif metodo == "Gauss-Seidel":
            if not tiene_diagonal_dominante(A):
                if not messagebox.askyesno("Advertencia - Gauss-Seidel", "La matriz NO es diagonal dominante.\n¿Desea continuar?"):
                    return
            tol = float(entry_tol.get())
            maxit = int(entry_maxit.get())
            x, k = gauss_seidel_iterativo(A, b, tol=tol, maxit=maxit)
            descripcion = f"Método: Gauss-Seidel (iterativo)\nTolerancia = {tol}, iteraciones máximas = {maxit}."
            detalle = f"Iteraciones usadas: {k}\n"

        else:
            messagebox.showwarning("Atención", "Selecciona un método antes de continuar.")
            return

        resultado_lines = [f"x{i+1} = {val:.6f}" for i, val in enumerate(x)]
        resultado_texto = "\n".join(resultado_lines)
        verif = A.dot(x)
        verif_lines = ", ".join([f"{v:.6f}" for v in verif])

        texto_mostrar = (f"{descripcion}\n\nResultado final:\n{resultado_texto}\n\n"
                         f"{detalle}\nVerificación A·x = {verif_lines}")

        text_result.config(state="normal")
        text_result.delete(1.0, tk.END)
        text_result.insert(tk.END, texto_mostrar)
        text_result.config(state="disabled")

    except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un error:\n{e}")


def limpiar():
    entry_A.delete(0, tk.END)
    entry_b.delete(0, tk.END)
    entry_tol.delete(0, tk.END)
    entry_tol.insert(0, "1e-6")
    entry_maxit.delete(0, tk.END)
    entry_maxit.insert(0, "100")
    combo_metodo.set('')
    text_result.config(state="normal")
    text_result.delete(1.0, tk.END)
    text_result.config(state="disabled")


# ----------------------------------------------------------
# VENTANA PRINCIPAL (ESTILO MASCULINO / OSCURO)
# ----------------------------------------------------------

root = tk.Tk()
root.title("Aplicación 2: Cholesky, Jacobi y Gauss-Seidel")
root.geometry("800x600")
root.config(bg="#1E1E1E")  # fondo oscuro

# Título
tk.Label(root, text="Aplicación 2: Cholesky, Jacobi y Gauss-Seidel",
         font=("Arial", 14, "bold"), bg="#1E1E1E", fg="#FFFFFF").pack(pady=10)

# Marco para entradas
frame = tk.Frame(root, bg="#1E1E1E")
frame.pack(pady=10)

tk.Label(frame, text="Matriz A (ej: [[4,1],[1,3]])", bg="#1E1E1E", fg="#FFFFFF").grid(row=0, column=0, sticky="w", padx=5)
entry_A = tk.Entry(frame, width=60, bg="#252526", fg="#FFFFFF", insertbackground="white")
entry_A.grid(row=1, column=0, padx=5, pady=3)

tk.Label(frame, text="Vector b (ej: [1,2])", bg="#1E1E1E", fg="#FFFFFF").grid(row=2, column=0, sticky="w", padx=5)
entry_b = tk.Entry(frame, width=60, bg="#252526", fg="#FFFFFF", insertbackground="white")
entry_b.grid(row=3, column=0, padx=5, pady=3)

# Parámetros para iterativos
subframe = tk.Frame(frame, bg="#1E1E1E")
subframe.grid(row=4, column=0, pady=6, sticky="w", padx=5)

tk.Label(subframe, text="Tolerancia (tol):", bg="#1E1E1E", fg="#FFFFFF").grid(row=0, column=0, sticky="e")
entry_tol = tk.Entry(subframe, width=12, bg="#252526", fg="#FFFFFF", insertbackground="white")
entry_tol.grid(row=0, column=1, padx=5)
entry_tol.insert(0, "1e-6")

tk.Label(subframe, text="Iteraciones máx.:", bg="#1E1E1E", fg="#FFFFFF").grid(row=0, column=2, sticky="e")
entry_maxit = tk.Entry(subframe, width=8, bg="#252526", fg="#FFFFFF", insertbackground="white")
entry_maxit.grid(row=0, column=3, padx=5)
entry_maxit.insert(0, "100")

# Menú desplegable para seleccionar el método
tk.Label(frame, text="Selecciona el método:", bg="#1E1E1E", fg="#FFFFFF").grid(row=5, column=0, sticky="w", padx=5, pady=(6,0))
combo_metodo = ttk.Combobox(frame, values=["Cholesky", "Jacobi", "Gauss-Seidel"], state="readonly", width=40)
combo_metodo.grid(row=6, column=0, padx=5, pady=4)

# Botones calcular / limpiar
frame_bot = tk.Frame(root, bg="#1E1E1E")
frame_bot.pack(pady=8)
btn_calcular = tk.Button(frame_bot, text="Calcular", command=calcular, bg="#0078D7", fg="white", width=15, relief="flat")
btn_calcular.grid(row=0, column=0, padx=8)
btn_limpiar = tk.Button(frame_bot, text="Limpiar", command=limpiar, bg="#252526", fg="white", width=15, relief="flat")
btn_limpiar.grid(row=0, column=1, padx=8)

# Cuadro de texto para mostrar resultados (misma ventana)
tk.Label(root, text="Resultado:", bg="#1E1E1E", fg="#FFFFFF").pack(pady=(10,0))
text_result = tk.Text(root, height=12, width=85, state="disabled", bg="#252526", fg="#FFFFFF", insertbackground="white", relief="flat", bd=2)
text_result.pack(pady=5)

# Pie / crédito pequeño
tk.Label(root, text="© 2025 - JOSE LUIS | Métodos Numéricos - aplicacion 2", bg="#1E1E1E", fg="gray").pack(side="bottom", pady=6)

# Ejecutar la aplicación
root.mainloop()