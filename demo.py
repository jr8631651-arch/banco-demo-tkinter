"""Demostración en consola con datos ficticios (usa una base temporal)."""
import tempfile
from pathlib import Path

from banco.datos import RepositorioBanco
from banco.reglas import ErrorBancario, ServicioBancario, formatear_dinero


def intentar(descripcion, accion):
    try:
        cuenta = accion()
        print(f"OK        {descripcion:<34} saldo {formatear_dinero(cuenta.saldo_centavos)}")
        return cuenta
    except ErrorBancario as error:
        print(f"RECHAZADO {descripcion:<34} {error}")


with tempfile.TemporaryDirectory() as carpeta:
    ruta = Path(carpeta) / "demo.db"
    repositorio = RepositorioBanco(ruta)
    banco = ServicioBancario(repositorio)
    n = intentar("Abrir: Ana López Ficticia", lambda: banco.abrir_cuenta("Ana López Ficticia")).numero
    intentar("Depositar 1500.50", lambda: banco.depositar(n, "1500.50"))
    intentar("Retirar 500.25", lambda: banco.retirar(n, "500.25"))
    intentar("Depositar 10.999", lambda: banco.depositar(n, "10.999"))
    intentar("Depositar -50", lambda: banco.depositar(n, "-50"))
    intentar("Retirar 5000", lambda: banco.retirar(n, "5000"))
    intentar("Depositar en cuenta inexistente", lambda: banco.depositar("no-existe", "10"))
    intentar("Retirar todo (1000.25)", lambda: banco.retirar(n, "1000.25"))
    repositorio.cerrar()

    print("\n--- Reinicio de la aplicación ---")
    repositorio = RepositorioBanco(ruta)
    banco = ServicioBancario(repositorio)
    cuenta = banco.buscar_cuenta(n)
    print(f"Cuenta {cuenta.numero} ({cuenta.titular}): {formatear_dinero(cuenta.saldo_centavos)}")
    for m in reversed(banco.historial(n)):
        print(f"  {m.fecha}  {m.numero_cuenta}  {m.tipo:<8} {formatear_dinero(m.importe_centavos)}")
    repositorio.cerrar()
