# Guion de presentación

## Cómo colaboran las clases
    Usuario -> AplicacionBancaria -> ServicioBancario -> RepositorioBanco -> SQLite

- `AplicacionBancaria` (interfaz.py): lee los formularios y muestra resultados. No calcula saldos.
- `ServicioBancario` (reglas.py): valida y decide si la operación procede.
- `RepositorioBanco` (datos.py): ejecuta consultas parametrizadas y controla la transacción.
- `Cuenta` y `Movimiento`: transportan los datos entre capas.
- `ErrorBancario` y subclases: comunican el rechazo a la interfaz.

Ejemplo, retirar $350.00:
1. El botón llama a `AplicacionBancaria.retirar()`.
2. Esta llama a `ServicioBancario.retirar(numero, "350.00")`.
3. El servicio convierte el texto a 35000 centavos y abre `transaccion()`.
4. Consulta la `Cuenta` y comprueba el saldo.
5. El repositorio actualiza el saldo e inserta el movimiento; se confirman juntos.
6. La interfaz vuelve a mostrar saldo e historial.

## Demostración en vivo (base vacía)
| # | Acción | Esperado |
|---|---|---|
| 1 | Abrir cuenta "Ana López Ficticia" | $0.00 |
| 2 | Depositar 1000.00 | $1,000.00 |
| 3 | Retirar 350.00 | $650.00 |
| 4 | Retirar 700.00 | Saldo insuficiente; $650.00 y 2 movimientos |
| 5 | Depositar abc | Importe inválido; $650.00 y 2 movimientos |
| 6 | Cerrar, abrir y seleccionar la cuenta | $650.00 y 2 movimientos |
| 7 | Retirar 650.00 | $0.00 y 3 movimientos |
