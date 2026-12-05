import sqlite3
import tempfile
import unittest
from pathlib import Path

from banco.datos import RepositorioBanco
from banco.reglas import (CuentaInexistente, ImporteInvalido, SaldoInsuficiente,
                          ServicioBancario, TitularInvalido, convertir_a_centavos)


class PruebasBanco(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = Path(self.carpeta.name) / "t.db"
        self.repo = RepositorioBanco(self.ruta)
        self.banco = ServicioBancario(self.repo)
        self.numero = self.banco.abrir_cuenta("Cliente Ficticio").numero

    def tearDown(self):
        self.repo.cerrar()
        self.carpeta.cleanup()

    def estado(self):
        return self.banco.buscar_cuenta(self.numero), self.banco.historial(self.numero)

    def test_apertura(self):
        cuenta, historial = self.estado()
        self.assertEqual((cuenta.saldo_centavos, historial), (0, []))
        for nombre in ("", "   ", "Ana", "Ana 123", ". ."):
            with self.assertRaises(TitularInvalido):
                self.banco.abrir_cuenta(nombre)

    def test_numero_unico_ante_colision(self):
        numeros = iter([self.numero, "0000000001"])
        banco = ServicioBancario(self.repo, lambda: next(numeros))
        self.assertEqual(banco.abrir_cuenta("Otra Persona").numero, "0000000001")

    def test_importes(self):
        self.assertEqual([convertir_a_centavos(t) for t in ("1", "0.1", "0.01", " 25.50 ")], [100, 10, 1, 2550])
        for texto in ("", "0", "0.00", "-1", "+1", "1.001", "1,5", "abc", "1e3", "nan", "inf", ".5", "5.", "١"):
            with self.assertRaises(ImporteInvalido, msg=texto):
                convertir_a_centavos(texto)

    def test_retiro_total_deja_cero_sin_error_de_redondeo(self):
        self.banco.depositar(self.numero, "0.10")
        self.banco.depositar(self.numero, "0.20")
        self.assertEqual(self.banco.retirar(self.numero, "0.30").saldo_centavos, 0)

    def test_rechazos_no_modifican_nada(self):
        self.banco.depositar(self.numero, "100")
        antes = self.estado()
        with self.assertRaises(SaldoInsuficiente):
            self.banco.retirar(self.numero, "100.01")
        with self.assertRaises(ImporteInvalido):
            self.banco.depositar(self.numero, "x")
        with self.assertRaises(CuentaInexistente):
            self.banco.depositar("' OR 1=1 --", "5")
        self.assertEqual(self.estado(), antes)

    def test_fallo_al_guardar_movimiento_revierte_el_saldo(self):
        self.banco.depositar(self.numero, "100")
        antes = self.estado()
        self.repo._conexion.execute(
            "CREATE TRIGGER falla BEFORE INSERT ON movimientos "
            "BEGIN SELECT RAISE(ABORT, 'fallo simulado'); END")
        with self.assertRaises(sqlite3.Error):
            self.banco.depositar(self.numero, "50")
        self.assertEqual(self.estado(), antes)

    def test_persistencia_tras_reinicio(self):
        self.banco.depositar(self.numero, "75.50")
        antes = self.estado()
        self.repo.cerrar()
        self.repo = RepositorioBanco(self.ruta)
        self.banco = ServicioBancario(self.repo)
        self.assertEqual(self.estado(), antes)


if __name__ == "__main__":
    unittest.main()
