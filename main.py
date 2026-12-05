"""Punto de entrada: python main.py"""
import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from banco.datos import RepositorioBanco
from banco.interfaz import AplicacionBancaria
from banco.reglas import ServicioBancario

RUTA_BD = Path(__file__).with_name("banco.db")


def main():
    raiz = tk.Tk()
    try:
        repositorio = RepositorioBanco(RUTA_BD)
    except sqlite3.Error as error:
        messagebox.showerror("Error", f"No se pudo abrir la base de datos:\n{error}")
        raiz.destroy()
        return
    AplicacionBancaria(raiz, ServicioBancario(repositorio))
    try:
        raiz.mainloop()
    finally:
        repositorio.cerrar()


if __name__ == "__main__":
    main()
