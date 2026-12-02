-- Esquema de la Plataforma de Auditoría STRIDE.
-- PostgreSQL ejecuta este archivo una sola vez, al crear la base por
-- primera vez. Para volver a aplicarlo: ./scripts/reiniciar_datos.sh
--
-- Tablas y su almacén en el DFD de nivel 1:
--   usuarios  -> 3.9  Usuarios y roles
--   casos     -> 3.10 Casos STRIDE
--   intentos  -> 3.13 Intentos y resultados
--   bitacora  -> 3.13 Bitácora (solo se agregan registros)

BEGIN;

CREATE TABLE usuarios (
    id                 SERIAL PRIMARY KEY,
    correo             VARCHAR(254) NOT NULL UNIQUE,
    nombre             VARCHAR(120) NOT NULL,
    hash_contrasena    TEXT         NOT NULL,          -- Argon2id, nunca texto plano
    rol                VARCHAR(10)  NOT NULL CHECK (rol IN ('analista', 'auditor')),
    intentos_fallidos  SMALLINT     NOT NULL DEFAULT 0 CHECK (intentos_fallidos >= 0),
    bloqueado_hasta    TIMESTAMPTZ,
    activo             BOOLEAN      NOT NULL DEFAULT TRUE,
    creado_en          TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE casos (
    id                   SERIAL PRIMARY KEY,
    titulo               VARCHAR(150) NOT NULL,
    categoria_stride     VARCHAR(30)  NOT NULL CHECK (categoria_stride IN (
                             'suplantacion', 'manipulacion', 'repudio',
                             'divulgacion', 'denegacion', 'elevacion')),
    descripcion          TEXT         NOT NULL,
    script_inicio        TEXT         NOT NULL,   -- crea el escenario vulnerable
    entradas             TEXT         NOT NULL DEFAULT '',
    salida_esperada      TEXT         NOT NULL,
    script_sanitizacion  TEXT         NOT NULL,
    script_estado_final  TEXT         NOT NULL,
    tiempo_limite_seg    SMALLINT     NOT NULL DEFAULT 10 CHECK (tiempo_limite_seg BETWEEN 1 AND 60),
    publicado            BOOLEAN      NOT NULL DEFAULT FALSE,
    creado_por           INTEGER      NOT NULL REFERENCES usuarios (id),
    creado_en            TIMESTAMPTZ  NOT NULL DEFAULT now(),
    actualizado_en       TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE intentos (
    id                SERIAL PRIMARY KEY,
    caso_id           INTEGER      NOT NULL REFERENCES casos (id),
    analista_id       INTEGER      NOT NULL REFERENCES usuarios (id),
    -- Nombres aleatorios dentro de la carpeta privada (3.11), nunca el nombre original.
    archivo_script    VARCHAR(80)  NOT NULL,
    archivo_documento VARCHAR(80),
    sha256_script     CHAR(64)     NOT NULL,
    estado            VARCHAR(20)  NOT NULL DEFAULT 'recibido' CHECK (estado IN (
                          'recibido', 'rechazado', 'en_cola', 'ejecutando',
                          'aprobada', 'auditoria_fallida')),
    motivo            TEXT,
    hallazgos_bandit  JSONB,
    resultado_etapas  JSONB,       -- salida, estado final y sanitización
    salida            TEXT,
    codigo_salida     INTEGER,
    duracion_ms       INTEGER,
    creado_en         TIMESTAMPTZ  NOT NULL DEFAULT now(),
    actualizado_en    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX idx_intentos_analista ON intentos (analista_id);
CREATE INDEX idx_intentos_caso     ON intentos (caso_id);

CREATE TABLE bitacora (
    id          BIGSERIAL    PRIMARY KEY,
    momento     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    usuario_id  INTEGER      REFERENCES usuarios (id),
    evento      VARCHAR(50)  NOT NULL,   -- acceso_ok, acceso_fallido, caso_creado, intento_enviado...
    detalle     JSONB,
    ip          INET
);

CREATE INDEX idx_bitacora_momento ON bitacora (momento);

COMMIT;
