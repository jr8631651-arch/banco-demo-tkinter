"""Prueba de la ventana real (Tkinter). Se omite si no hay Tkinter o pantalla."""
import unittest
from unittest.mock import patch

try:
    import tkinter as tk
    from banco.interfaz import AplicacionBancaria
except ImportError:
    tk = None

from banco.datos import RepositorioBanco
from banco.reglas import ServicioBancario


@unittest.skipIf(tk is None, "Tkinter no está instalado")
class PruebaInterfaz(unittest.TestCase):
    def test_flujo_en_la_ventana(self):
        try:
            raiz = tk.Tk()
        except tk.TclError:
            self.skipTest("No hay pantalla disponible")
        raiz.withdraw()
        repositorio = RepositorioBanco(":memory:")
        try:
            with patch("banco.interfaz.messagebox"):
                app = AplicacionBancaria(raiz, ServicioBancario(repositorio))
                app.titular.set("Ana Prueba")
                app.abrir_cuenta()
                self.assertEqual(app.saldo.get(), "Saldo: $0.00")
                pasos = [(app.depositar, "1000.00", "$1,000.00"),
                         (app.retirar, "350.00", "$650.00"),
                         (app.retirar, "700.00", "$650.00"),
                         (app.depositar, "abc", "$650.00"),
                         (app.retirar, "650.00", "$0.00")]
                for accion, importe, saldo in pasos:
                    app.importe.set(importe)
                    accion()
                    self.assertEqual(app.saldo.get(), f"Saldo: {saldo}")
                self.assertEqual(len(app.tabla.get_children()), 3)
        finally:
            repositorio.cerrar()
            raiz.destroy()


if __name__ == "__main__":
    unittest.main()
