# Banco Demo: Python + Tkinter + SQLite

Proyecto educativo. Use únicamente datos ficticios.

## Documentación
- [Instalación y ejecución](docs/INSTALACION.md)
- [Manual de usuario](docs/MANUAL_USUARIO.md)
- [Evidencia de pruebas automáticas](docs/EVIDENCIA.md)
- [Evidencia en la interfaz, con capturas](docs/EVIDENCIA_INTERFAZ.md)
- [Presentación y colaboración de clases](docs/PRESENTACION.md)
- Inicialización de la base: `inicializar_bd.py` y `banco/esquema.sql`

## Ejecutar
Requiere Python 3.8 o posterior con Tkinter (sin paquetes externos).
En Debian/Ubuntu: `sudo apt install python3-tk`.

    python main.py                  # aplicación (crea banco.db junto a main.py)
    python demo.py                  # demostración en consola, base temporal
    python -m unittest discover -s tests -t .

## Arquitectura
    Interfaz (interfaz.py) -> Reglas (reglas.py) -> Datos (datos.py) -> SQLite

| Clase | Responsabilidad |
|---|---|
| AplicacionBancaria | Formularios, mensajes e historial |
| ServicioBancario | abrir_cuenta, buscar_cuenta, depositar, retirar, historial |
| RepositorioBanco | Consultas parametrizadas y transacciones |
| Cuenta, Movimiento | Datos inmutables |
| ErrorBancario y subclases | Rechazos con mensaje para el usuario |

## Decisiones de diseño
- Dinero en centavos (enteros): sin errores de redondeo.
- Saldo y movimiento en una transacción `BEGIN IMMEDIATE`; si algo falla, ROLLBACK.
- La base impide saldos negativos y números de cuenta repetidos.
- "Nombre completo" = al menos nombre y apellido.
- Importes con punto decimal, sin comas, máximo 12 dígitos enteros.

## Fuera de alcance
No hay autenticación, transferencias ni cierre de cuentas.
