"""Reglas bancarias. No depende de Tkinter."""
import re
import secrets
import sqlite3
from datetime import datetime

from .datos import Cuenta

PATRON_IMPORTE = re.compile(r"[0-9]{1,12}(\.[0-9]{1,2})?")


class ErrorBancario(Exception):
    """Base de los errores que se muestran al usuario."""


class TitularInvalido(ErrorBancario):
    pass


class ImporteInvalido(ErrorBancario):
    pass


class CuentaInexistente(ErrorBancario):
    pass


class SaldoInsuficiente(ErrorBancario):
    pass


def convertir_a_centavos(texto):
    """Convierte '150.5' en 15050. Rechaza signos, comas y más de dos decimales."""
    texto = texto.strip()
    if not PATRON_IMPORTE.fullmatch(texto):
        raise ImporteInvalido(
            "Importe inválido. Use números positivos con punto decimal y hasta "
            "dos decimales, sin comas ni símbolos (ejemplo: 1500.50)."
        )
    entero, _, decimales = texto.partition(".")
    centavos = int(entero) * 100 + int(decimales.ljust(2, "0"))
    if centavos == 0:
        raise ImporteInvalido("El importe debe ser mayor que cero.")
    return centavos


def formatear_dinero(centavos):
    """Convierte centavos en texto: 65000 -> '$650.00'."""
    return f"${centavos // 100:,}.{centavos % 100:02d}"


def generar_numero_cuenta():
    """Número aleatorio de 10 dígitos."""
    return f"{secrets.randbelow(10**10):010d}"


class ServicioBancario:
    """Operaciones bancarias: apertura, consulta, depósito y retiro."""

    def __init__(self, repositorio, generador_numeros=generar_numero_cuenta):
        self._repositorio = repositorio
        self._generar_numero = generador_numeros

    def abrir_cuenta(self, titular):
        """Valida el nombre y crea una cuenta con saldo cero."""
        nombre = " ".join(titular.split())
        palabras = nombre.split()
        if len(palabras) < 2 or any(sum(c.isalpha() for c in p) < 1 for p in palabras):
            raise TitularInvalido("Escriba el nombre completo del titular (nombre y apellido).")
        if not all(c.isalpha() or c in " .'-" for c in nombre):
            raise TitularInvalido("El nombre solo puede contener letras, espacios, puntos, guiones o apóstrofos.")

        # La clave primaria garantiza unicidad; ante una colisión se reintenta.
        for _ in range(20):
            cuenta = Cuenta(self._generar_numero(), nombre, 0, self._ahora())
            try:
                with self._repositorio.transaccion():
                    self._repositorio.insertar_cuenta(cuenta)
                return cuenta
            except sqlite3.IntegrityError:
                continue
        raise ErrorBancario("No fue posible generar un número de cuenta único.")

    def buscar_cuenta(self, numero):
        """Devuelve la cuenta o lanza CuentaInexistente."""
        cuenta = self._repositorio.obtener_cuenta(numero.strip())
        if cuenta is None:
            raise CuentaInexistente(f"No existe la cuenta '{numero.strip()}'.")
        return cuenta

    def listar_cuentas(self):
        """Cuentas disponibles para seleccionar."""
        return self._repositorio.listar_cuentas()

    def historial(self, numero):
        """Movimientos de una cuenta existente."""
        return self._repositorio.listar_movimientos(self.buscar_cuenta(numero).numero)

    def depositar(self, numero, importe_texto):
        """Valida el importe y lo suma al saldo."""
        return self._registrar(numero, "DEPOSITO", convertir_a_centavos(importe_texto))

    def retirar(self, numero, importe_texto):
        """Valida el importe y los fondos, y lo resta del saldo."""
        return self._registrar(numero, "RETIRO", convertir_a_centavos(importe_texto))

    def _registrar(self, numero, tipo, importe):
        """Saldo y movimiento se guardan en la misma transacción."""
        with self._repositorio.transaccion():
            cuenta = self.buscar_cuenta(numero)
            if tipo == "RETIRO":
                if importe > cuenta.saldo_centavos:
                    raise SaldoInsuficiente(
                        "Saldo insuficiente. Disponible: "
                        f"{formatear_dinero(cuenta.saldo_centavos)}."
                    )
                nuevo_saldo = cuenta.saldo_centavos - importe
            else:
                nuevo_saldo = cuenta.saldo_centavos + importe
            self._repositorio.actualizar_saldo(cuenta.numero, nuevo_saldo)
            self._repositorio.insertar_movimiento(cuenta.numero, tipo, importe, self._ahora())
        return self.buscar_cuenta(numero)

    @staticmethod
    def _ahora():
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
