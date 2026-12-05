"""Interfaz gráfica. Solo presenta datos y delega en ServicioBancario."""
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from .reglas import ErrorBancario, formatear_dinero


class AplicacionBancaria(ttk.Frame):
    def __init__(self, raiz, servicio):
        super().__init__(raiz, padding=12)
        self._servicio = servicio
        self._numero_activo = None

        self.titular = tk.StringVar()
        self.busqueda = tk.StringVar()
        self.importe = tk.StringVar()
        self.datos_cuenta = tk.StringVar(value="Ninguna cuenta seleccionada")
        self.saldo = tk.StringVar(value="Saldo: —")

        raiz.title("Banco Demo (datos ficticios)")
        raiz.minsize(760, 520)
        self.pack(fill="both", expand=True)
        self._crear_widgets()
        self._refrescar_lista()

    def _crear_widgets(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        apertura = ttk.LabelFrame(self, text="Abrir cuenta", padding=8)
        apertura.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Label(apertura, text="Nombre completo del titular:").pack(side="left")
        entrada = ttk.Entry(apertura, textvariable=self.titular, width=36)
        entrada.pack(side="left", padx=8)
        entrada.bind("<Return>", lambda _e: self.abrir_cuenta())
        ttk.Button(apertura, text="Abrir cuenta", command=self.abrir_cuenta).pack(side="left")

        cuentas = ttk.LabelFrame(self, text="Cuentas", padding=8)
        cuentas.grid(row=1, column=0, sticky="ns", padx=(0, 8), pady=8)
        ttk.Label(cuentas, text="Número de cuenta:").pack(anchor="w")
        buscador = ttk.Entry(cuentas, textvariable=self.busqueda)
        buscador.pack(fill="x")
        buscador.bind("<Return>", lambda _e: self.buscar())
        ttk.Button(cuentas, text="Buscar", command=self.buscar).pack(fill="x", pady=4)
        self.lista = tk.Listbox(cuentas, width=36, exportselection=False)
        self.lista.pack(fill="both", expand=True)
        self.lista.bind("<<ListboxSelect>>", self._al_seleccionar)

        detalle = ttk.Frame(self)
        detalle.grid(row=1, column=1, sticky="nsew", pady=8)
        detalle.columnconfigure(0, weight=1)
        detalle.rowconfigure(2, weight=1)

        resumen = ttk.LabelFrame(detalle, text="Cuenta activa", padding=8)
        resumen.grid(row=0, column=0, sticky="ew")
        ttk.Label(resumen, textvariable=self.datos_cuenta).pack(anchor="w")
        ttk.Label(resumen, textvariable=self.saldo, font=("TkDefaultFont", 18, "bold")).pack(anchor="w")
        ttk.Button(resumen, text="Consultar saldo", command=self.consultar_saldo).pack(anchor="e")

        operaciones = ttk.LabelFrame(detalle, text="Depósitos y retiros", padding=8)
        operaciones.grid(row=1, column=0, sticky="ew", pady=8)
        ttk.Label(operaciones, text="Importe: $").pack(side="left")
        ttk.Entry(operaciones, textvariable=self.importe, width=16).pack(side="left", padx=(0, 8))
        ttk.Button(operaciones, text="Depositar", command=self.depositar).pack(side="left")
        ttk.Button(operaciones, text="Retirar", command=self.retirar).pack(side="left", padx=8)

        historial = ttk.LabelFrame(detalle, text="Historial", padding=8)
        historial.grid(row=2, column=0, sticky="nsew")
        self.tabla = ttk.Treeview(historial, columns=("fecha", "tipo", "importe"), show="headings")
        for columna, titulo, ancho in (("fecha", "Fecha", 160), ("tipo", "Operación", 100), ("importe", "Importe", 110)):
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(columna, width=ancho, anchor="e" if columna == "importe" else "w")
        barra = ttk.Scrollbar(historial, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

    # --- Acciones ---
    def _ejecutar(self, accion):
        """Manejo de errores común a todas las acciones."""
        try:
            accion()
            return True
        except ErrorBancario as error:
            messagebox.showwarning("Operación rechazada", str(error))
        except sqlite3.Error as error:
            messagebox.showerror("Error de base de datos", f"No se completó la operación.\n{error}")
        return False

    def abrir_cuenta(self):
        def accion():
            cuenta = self._servicio.abrir_cuenta(self.titular.get())
            self.titular.set("")
            self._refrescar_lista()
            self._mostrar(cuenta.numero)
            messagebox.showinfo("Cuenta creada", f"Número de cuenta: {cuenta.numero}\nSaldo inicial: $0.00")
        self._ejecutar(accion)

    def buscar(self):
        self._ejecutar(lambda: self._mostrar(self.busqueda.get()))

    def consultar_saldo(self):
        def accion():
            cuenta = self._servicio.buscar_cuenta(self._cuenta_activa())
            self._mostrar(cuenta.numero)
            messagebox.showinfo("Saldo", f"Saldo disponible: {formatear_dinero(cuenta.saldo_centavos)}")
        self._ejecutar(accion)

    def depositar(self):
        self._operar(self._servicio.depositar, "Depósito")

    def retirar(self):
        self._operar(self._servicio.retirar, "Retiro")

    def _operar(self, operacion, nombre):
        def accion():
            cuenta = operacion(self._cuenta_activa(), self.importe.get())
            self.importe.set("")
            self._mostrar(cuenta.numero)
            messagebox.showinfo(f"{nombre} realizado", f"Nuevo saldo: {formatear_dinero(cuenta.saldo_centavos)}")
        self._ejecutar(accion)

    def _cuenta_activa(self):
        if self._numero_activo is None:
            raise ErrorBancario("Primero seleccione o busque una cuenta.")
        return self._numero_activo

    def _al_seleccionar(self, _evento):
        seleccion = self.lista.curselection()
        if seleccion:
            numero = self.lista.get(seleccion[0]).split(" · ")[0]
            self._ejecutar(lambda: self._mostrar(numero))

    # --- Presentación ---
    def _refrescar_lista(self):
        self.lista.delete(0, "end")
        for cuenta in self._servicio.listar_cuentas():
            self.lista.insert("end", f"{cuenta.numero} · {cuenta.titular}")

    def _mostrar(self, numero):
        try:
            cuenta = self._servicio.buscar_cuenta(numero)
        except ErrorBancario:
            self._limpiar_detalle()  # evita operar sobre la cuenta anterior
            raise
        self._numero_activo = cuenta.numero
        self.datos_cuenta.set(f"{cuenta.titular}  |  Cuenta {cuenta.numero}")
        self.saldo.set(f"Saldo: {formatear_dinero(cuenta.saldo_centavos)}")
        self.tabla.delete(*self.tabla.get_children())
        for mov in self._servicio.historial(cuenta.numero):
            tipo = "Depósito" if mov.tipo == "DEPOSITO" else "Retiro"
            self.tabla.insert("", "end", values=(mov.fecha, tipo, formatear_dinero(mov.importe_centavos)))

    def _limpiar_detalle(self):
        self._numero_activo = None
        self.datos_cuenta.set("Ninguna cuenta seleccionada")
        self.saldo.set("Saldo: —")
        self.tabla.delete(*self.tabla.get_children())
        self.lista.selection_clear(0, "end")
