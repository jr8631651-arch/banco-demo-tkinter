"""Crea la base de datos y sus tablas: python inicializar_bd.py

No borra datos existentes. main.py también la crea automáticamente.
"""
from pathlib import Path

from banco.datos import RepositorioBanco

RUTA_BD = Path(__file__).with_name("banco.db")

if __name__ == "__main__":
    RepositorioBanco(RUTA_BD).cerrar()
    print(f"Base de datos lista: {RUTA_BD}")
