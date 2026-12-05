-- Esquema de la base de datos. Importes en centavos (enteros).
CREATE TABLE IF NOT EXISTS cuentas (
    numero         TEXT PRIMARY KEY,
    titular        TEXT NOT NULL CHECK (length(trim(titular)) > 0),
    saldo_centavos INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0),
    fecha_apertura TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS movimientos (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta    TEXT NOT NULL REFERENCES cuentas(numero),
    tipo             TEXT NOT NULL CHECK (tipo IN ('DEPOSITO', 'RETIRO')),
    importe_centavos INTEGER NOT NULL CHECK (importe_centavos > 0),
    fecha            TEXT NOT NULL
);
