CREATE TABLE IF NOT EXISTS usuario (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    email TEXT NOT NULL COLLATE NOCASE UNIQUE CHECK (length(trim(email)) > 0),
    password_hash TEXT NOT NULL,
    rol TEXT NOT NULL DEFAULT 'cliente'
        CHECK (rol IN ('cliente', 'administrador'))
);

CREATE TABLE IF NOT EXISTS destino (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    pais TEXT NOT NULL CHECK (length(trim(pais)) > 0),
    descripcion TEXT NOT NULL CHECK (length(trim(descripcion)) > 0),
    precio NUMERIC NOT NULL CHECK (precio > 0)
);

CREATE TABLE IF NOT EXISTS paquete (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    fecha_inicio TEXT NOT NULL CHECK (date(fecha_inicio) IS NOT NULL),
    fecha_termino TEXT NOT NULL CHECK (date(fecha_termino) IS NOT NULL),
    cupos_totales INTEGER NOT NULL CHECK (cupos_totales >= 1),
    cupos INTEGER NOT NULL CHECK (cupos >= 0 AND cupos <= cupos_totales),
    CHECK (date(fecha_termino) >= date(fecha_inicio))
);

CREATE TABLE IF NOT EXISTS paquete_destino (
    id_paquete INTEGER NOT NULL,
    id_destino INTEGER NOT NULL,
    PRIMARY KEY (id_paquete, id_destino),
    FOREIGN KEY (id_paquete) REFERENCES paquete(id) ON DELETE CASCADE,
    FOREIGN KEY (id_destino) REFERENCES destino(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS reserva (
    id INTEGER PRIMARY KEY,
    id_cliente INTEGER NOT NULL,
    id_paquete INTEGER NOT NULL,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado TEXT NOT NULL DEFAULT 'vigente'
        CHECK (estado IN ('vigente', 'anulada')),
    FOREIGN KEY (id_cliente) REFERENCES usuario(id) ON DELETE RESTRICT,
    FOREIGN KEY (id_paquete) REFERENCES paquete(id) ON DELETE RESTRICT
);
