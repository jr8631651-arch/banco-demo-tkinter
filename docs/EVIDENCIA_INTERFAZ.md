# Evidencia de pruebas en la interfaz gráfica

Ejecutadas manualmente el 2026-12-05 en Windows, desde PyCharm con Python 3.14.6.
Datos ficticios. La secuencia principal usa la cuenta de Maria Gomez; las capturas
de apertura e importe inválido corresponden a una cuenta de prueba anterior (luis Perez).

| Prueba | Esperado | Obtenido | Captura |
|---|---|---|---|
| Abrir cuenta | $0.00 y sin movimientos | $0.00 y sin movimientos | 1 |
| Depositar $1,000.00 y retirar $350.00 | $650.00 | $650.00 | 2 |
| Retirar $700.00 | Rechazo; saldo e historial sin cambios | Saldo insuficiente; $650.00 y 2 movimientos | 2 y 4 |
| Depositar `abc` (cuenta luis Perez, saldo $350.00) | Rechazo; sin movimiento nuevo | Importe inválido; $350.00 y 2 movimientos | 3 |
| Cerrar y volver a abrir | $650.00 y 2 movimientos | $650.00 y 2 movimientos | 4 |
| Retirar exactamente $650.00 | $0.00 | $0.00 y 3 movimientos | 5 y 6 |

## 1. Apertura de cuenta
![Apertura](capturas/1_apertura.png)

## 2. Saldo insuficiente
![Saldo insuficiente](capturas/2_saldo_insuficiente.png)

## 3. Importe inválido
![Importe inválido](capturas/3_importe_invalido.png)

## 4. Persistencia tras reiniciar
![Tras reiniciar](capturas/4_tras_reiniciar.png)

## 5. Retiro del saldo completo
![Aviso de retiro](capturas/5_retiro_total_aviso.png)

## 6. Saldo final
![Saldo cero](capturas/6_saldo_cero.png)
