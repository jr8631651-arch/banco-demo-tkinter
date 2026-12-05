# Instalación y ejecución desde cero

1. Instale Python 3.8 o posterior.
   - Windows: instalador de python.org; marque "Add python.exe to PATH" y conserve "tcl/tk".
   - macOS: instalador de python.org.
   - Ubuntu/Debian: `sudo apt install python3 python3-tk`
2. Compruebe Tkinter: `python -m tkinter` (debe abrir una ventana pequeña).
   En macOS y Linux use `python3` en lugar de `python`.
3. Descargue el proyecto: en GitHub, **Code > Download ZIP**, y descomprímalo
   (o `git clone <URL del repositorio>`).
4. Abra una terminal en la carpeta que contiene `main.py`.
5. Inicialice la base de datos: `python inicializar_bd.py`
6. Ejecute la aplicación: `python main.py`
7. Ejecute las pruebas: `python -m unittest discover -v -s tests -t .`
8. Regenere la evidencia: `python -m tests.evidencia`

No se requieren paquetes externos. Para empezar con una base vacía, cierre la
aplicación, borre `banco.db` y repita el paso 5.
