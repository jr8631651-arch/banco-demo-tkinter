"""Capa de acceso a datos (SQLite). No contiene reglas bancarias.

Los importes se guardan como enteros en centavos para evitar errores de redondeo.
"""
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Cuenta:
    """Cuenta bancaria tal como está guardada."""
    numero: str
    titular: str
    saldo_centavos: int
    fecha_apertura: str


@dataclass(frozen=True)
class Movimiento:
    """Depósito o retiro registrado."""
    id: int
    numero_cuenta: str
    tipo: str
    importe_centavos: int
    fecha: str


RUTA_ESQUEMA = Path(__file__).with_name("esquema.sql")


class RepositorioBanco:
    """Consultas parametrizadas sobre cuentas y movimientos."""

    def __init__(self, ruta_bd):
        # isolation_level=None: las transacciones se controlan explícitamente.
        self._conexion = sqlite3.connect(str(ruta_bd), isolation_level=None)
        self._conexion.execute("PRAGMA foreign_keys = ON")
        self._conexion.executescript(RUTA_ESQUEMA.read_text(encoding="utf-8"))

    @contextmanager
    def transaccion(self):
        """Confirma todo el bloque o lo revierte por completo."""
        self._conexion.execute("BEGIN IMMEDIATE")
        try:
            yield
            self._conexion.execute("COMMIT")
        except BaseException:
            if self._conexion.in_transaction:
                self._conexion.execute("ROLLBACK")
            raise

    def insertar_cuenta(self, cuenta):
        """Guarda una cuenta nueva; falla si el número ya existe."""
        self._conexion.execute(
            "INSERT INTO cuentas VALUES (?, ?, ?, ?)",
            (cuenta.numero, cuenta.titular, cuenta.saldo_centavos, cuenta.fecha_apertura),
        )

    def obtener_cuenta(self, numero):
        """Devuelve la Cuenta o None si no existe."""
        fila = self._conexion.execute(
            "SELECT numero, titular, saldo_centavos, fecha_apertura "
            "FROM cuentas WHERE numero = ?", (numero,)
        ).fetchone()
        return Cuenta(*fila) if fila else None

    def listar_cuentas(self):
        """Todas las cuentas ordenadas por titular."""
        filas = self._conexion.execute(
            "SELECT numero, titular, saldo_centavos, fecha_apertura "
            "FROM cuentas ORDER BY titular, numero"
        )
        return [Cuenta(*fila) for fila in filas]

    def actualizar_saldo(self, numero, saldo_centavos):
        """Reemplaza el saldo (usar dentro de una transacción)."""
        self._conexion.execute(
            "UPDATE cuentas SET saldo_centavos = ? WHERE numero = ?",
            (saldo_centavos, numero),
        )

    def insertar_movimiento(self, numero, tipo, importe_centavos, fecha):
        """Agrega un movimiento (usar dentro de una transacción)."""
        self._conexion.execute(
            "INSERT INTO movimientos (numero_cuenta, tipo, importe_centavos, fecha) "
            "VALUES (?, ?, ?, ?)", (numero, tipo, importe_centavos, fecha),
        )

    def listar_movimientos(self, numero):
        """Movimientos de una cuenta, del más reciente al más antiguo."""
        filas = self._conexion.execute(
            "SELECT id, numero_cuenta, tipo, importe_centavos, fecha "
            "FROM movimientos WHERE numero_cuenta = ? ORDER BY id DESC", (numero,)
        )
        return [Movimiento(*fila) for fila in filas]

    def cerrar(self):
        """Cierra la conexión."""
        self._conexion.close()
