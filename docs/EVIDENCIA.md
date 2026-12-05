# Evidencia de pruebas

Generada el 2026-12-05 16:17 con Python 3.13.18 en Linux.

## Pruebas mínimas (reglas bancarias y SQLite)

| # | Prueba | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|
| 1 | Abrir cuenta | saldo $0.00, 0 movimientos | saldo $0.00, 0 movimientos | Aprobada |
| 2 | Depositar $1,000.00 | saldo $1,000.00, 1 movimientos | saldo $1,000.00, 1 movimientos | Aprobada |
| 3 | Retirar $350.00 | saldo $650.00, 2 movimientos | saldo $650.00, 2 movimientos | Aprobada |
| 4 | Retirar $700.00 | SaldoInsuficiente, sin cambios | SaldoInsuficiente, sin cambios | Aprobada |
| 5 | Depositar importe inválido 'abc' | ImporteInvalido, sin cambios | ImporteInvalido, sin cambios | Aprobada |
| 6 | Reiniciar (proceso nuevo) | saldo e historial idénticos | saldo e historial idénticos | Aprobada |
| 7 | Retirar exactamente $650.00 | saldo $0.00, 3 movimientos | saldo $0.00, 3 movimientos | Aprobada |

## Pruebas automáticas

```
test_apertura (tests.test_banco.PruebasBanco.test_apertura) ... ok
test_fallo_al_guardar_movimiento_revierte_el_saldo (tests.test_banco.PruebasBanco.test_fallo_al_guardar_movimiento_revierte_el_saldo) ... ok
test_importes (tests.test_banco.PruebasBanco.test_importes) ... ok
test_numero_unico_ante_colision (tests.test_banco.PruebasBanco.test_numero_unico_ante_colision) ... ok
test_persistencia_tras_reinicio (tests.test_banco.PruebasBanco.test_persistencia_tras_reinicio) ... ok
test_rechazos_no_modifican_nada (tests.test_banco.PruebasBanco.test_rechazos_no_modifican_nada) ... ok
test_retiro_total_deja_cero_sin_error_de_redondeo (tests.test_banco.PruebasBanco.test_retiro_total_deja_cero_sin_error_de_redondeo) ... ok
test_flujo_en_la_ventana (tests.test_interfaz.PruebaInterfaz.test_flujo_en_la_ventana) ... skipped 'Tkinter no está instalado'

----------------------------------------------------------------------
Ran 8 tests in 0.032s

OK (skipped=1)
```
