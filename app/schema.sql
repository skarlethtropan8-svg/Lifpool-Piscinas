-- Lifpool Piscinas — esquema de base de datos

DROP TABLE IF EXISTS pago;
DROP TABLE IF EXISTS registro_tecnico;
DROP TABLE IF EXISTS mantencion;
DROP TABLE IF EXISTS piscina;
DROP TABLE IF EXISTS cliente;

CREATE TABLE cliente (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT NOT NULL,
    rut         TEXT,
    telefono    TEXT,
    email       TEXT,
    direccion   TEXT,
    comuna      TEXT,
    notas       TEXT,
    activo      INTEGER NOT NULL DEFAULT 1,
    creado_en   TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE piscina (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id    INTEGER NOT NULL REFERENCES cliente(id) ON DELETE CASCADE,
    nombre        TEXT NOT NULL,              -- ej. "Piscina principal"
    tipo          TEXT,                       -- hormigón / fibra / desmontable
    largo_m       REAL,
    ancho_m       REAL,
    profundidad_m REAL,
    volumen_m3    REAL,
    sistema       TEXT,                       -- cloro / sal / UV
    direccion     TEXT,
    notas         TEXT
);

CREATE TABLE mantencion (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    piscina_id     INTEGER NOT NULL REFERENCES piscina(id) ON DELETE CASCADE,
    fecha          TEXT NOT NULL,             -- YYYY-MM-DD
    hora           TEXT,
    tipo           TEXT NOT NULL DEFAULT 'Mantención periódica',
    tecnico        TEXT,
    estado         TEXT NOT NULL DEFAULT 'Pendiente',  -- Pendiente/Realizada/Reprogramada/Cancelada
    valor          INTEGER NOT NULL DEFAULT 0,         -- CLP
    observaciones  TEXT,
    creado_en      TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE registro_tecnico (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    mantencion_id  INTEGER NOT NULL UNIQUE REFERENCES mantencion(id) ON DELETE CASCADE,
    ph             REAL,
    cloro_ppm      REAL,
    alcalinidad    REAL,
    temperatura_c  REAL,
    productos      TEXT,                      -- químicos aplicados
    trabajos       TEXT,                      -- limpieza fondo, retrolavado, etc.
    observaciones  TEXT,
    registrado_en  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE pago (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    mantencion_id  INTEGER NOT NULL REFERENCES mantencion(id) ON DELETE CASCADE,
    monto          INTEGER NOT NULL,
    fecha          TEXT NOT NULL,
    medio          TEXT,                      -- Efectivo/Transferencia/Débito
    comentario     TEXT
);

CREATE INDEX idx_piscina_cliente ON piscina(cliente_id);
CREATE INDEX idx_mantencion_piscina ON mantencion(piscina_id);
CREATE INDEX idx_mantencion_fecha ON mantencion(fecha);
CREATE INDEX idx_pago_mantencion ON pago(mantencion_id);
