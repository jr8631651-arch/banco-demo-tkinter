"""Ejecuta las pruebas mínimas y escribe docs/EVIDENCIA.md.

Uso: python -m tests.evidencia
Cada fase corre en un proceso distinto para comprobar la persistencia real.
Prueba las reglas y SQLite; no maneja la ventana.
"""
import json
import platform
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from banco.datos import RepositorioBanco
from banco.reglas import ErrorBancario, ServicioBancario, formatear_dinero


def estado(banco, numero):
    cuenta = banco.buscar_cuenta(numero)
    movimientos = [[m.tipo, m.importe_centavos, m.fecha] for m in banco.historial(numero)]
    return cuenta.saldo_centavos, movimientos


def resumen(saldo, movimientos):
    return f"saldo {formatear_dinero(saldo)}, {len(movimientos)} movimientos"


def fase(nombre, ruta, numero, previo):
    repositorio = RepositorioBanco(ruta)
    banco = ServicioBancario(repositorio)
    filas = []

    def anotar(prueba, esperado, obtenido):
        filas.append([prueba, esperado, obtenido, "Aprobada" if esperado == obtenido else "FALLIDA"])

    if nombre == "1":
        numero = banco.abrir_cuenta("Ana López Ficticia").numero
        anotar("Abrir cuenta", "saldo $0.00, 0 movimientos", resumen(*estado(banco, numero)))
        banco.depositar(numero, "1000.00")
        anotar("Depositar $1,000.00", "saldo $1,000.00, 1 movimientos", resumen(*estado(banco, numero)))
        banco.retirar(numero, "350.00")
        anotar("Retirar $350.00", "saldo $650.00, 2 movimientos", resumen(*estado(banco, numero)))
        for titulo, accion, importe, error_esperado in (
                ("Retirar $700.00", banco.retirar, "700.00", "SaldoInsuficiente"),
                ("Depositar importe inválido 'abc'", banco.depositar, "abc", "ImporteInvalido")):
            antes = estado(banco, numero)
            try:
                accion(numero, importe)
                obtenido = "aceptada"
            except ErrorBancario as error:
                obtenido = type(error).__name__
            igual = "sin cambios" if estado(banco, numero) == antes else "con cambios"
            anotar(titulo, f"{error_esperado}, sin cambios", f"{obtenido}, {igual}")
    else:
        actual = json.loads(json.dumps(estado(banco, numero)))
        anotar("Reiniciar (proceso nuevo)", "saldo e historial idénticos",
               "saldo e historial idénticos" if actual == previo else "datos distintos")
        banco.retirar(numero, "650.00")
        anotar("Retirar exactamente $650.00", "saldo $0.00, 3 movimientos", resumen(*estado(banco, numero)))

    print(json.dumps({"filas": filas, "numero": numero, "estado": estado(banco, numero)}))
    repositorio.cerrar()


def ejecutar_fase(*argumentos):
    salida = subprocess.run([sys.executable, "-m", "tests.evidencia", *argumentos],
                            check=True, capture_output=True, text=True, encoding="ascii")
    return json.loads(salida.stdout)


def main():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = str(Path(carpeta) / "evidencia.db")
        uno = ejecutar_fase("1", ruta, "", "null")
        dos = ejecutar_fase("2", ruta, uno["numero"], json.dumps(uno["estado"]))
    filas = uno["filas"] + dos["filas"]
    pruebas = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v", "-s", "tests", "-t", "."],
                             capture_output=True, text=True, errors="replace")
    lineas = [
        "# Evidencia de pruebas", "",
        f"Generada el {datetime.now():%Y-%m-%d %H:%M} con Python {platform.python_version()} "
        f"en {platform.system()}.", "",
        "## Pruebas mínimas (reglas bancarias y SQLite)", "",
        "| # | Prueba | Resultado esperado | Resultado obtenido | Estado |",
        "|---|---|---|---|---|",
        *[f"| {i} | " + " | ".join(f) + " |" for i, f in enumerate(filas, 1)], "",
        "## Pruebas automáticas", "", "```", pruebas.stderr.strip(), "```", "",
    ]
    Path("docs/EVIDENCIA.md").write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    sys.exit(1 if pruebas.returncode or any(f[3] != "Aprobada" for f in filas) else 0)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        fase(sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4]))
    else:
        main()
