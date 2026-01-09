-- Crear tabla de Clientes
CREATE TABLE IF NOT EXISTS clientes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100),
    email VARCHAR(100)
);

-- Crear tabla de Facturas
CREATE TABLE IF NOT EXISTS facturas (
    id SERIAL PRIMARY KEY,
    folio VARCHAR(20),
    monto DECIMAL(10, 2),
    fecha DATE DEFAULT CURRENT_DATE,
    id_cliente INT REFERENCES clientes(id)
);

-- Crear tabla donde el BOT guardará el reporte (Snapshot)
CREATE TABLE IF NOT EXISTS reportes_clientes (
    id_cliente INT PRIMARY KEY,
    nombre_cliente VARCHAR(100),
    total_gastado DECIMAL(10, 2),
    cantidad_facturas INT,
    lista_folios TEXT[], -- Array de texto en Postgres
    categoria VARCHAR(20),
    ultima_actualizacion TIMESTAMP
);

-- DATOS DE PRUEBA (SEED) --

-- Insertar Clientes
INSERT INTO clientes (nombre, email) VALUES 
('Juan Pérez', 'juan@xrom.com'),
('Ana López', 'ana@xrom.com'),
('Carlos Slim', 'carlos@xrom.com');

-- Insertar Facturas
-- Juan (ID 1) gasta poco
INSERT INTO facturas (folio, monto, id_cliente) VALUES ('F-001', 500.00, 1);
INSERT INTO facturas (folio, monto, id_cliente) VALUES ('F-002', 120.00, 1);

-- Ana (ID 2) no tiene facturas aun

-- Carlos (ID 3) es VIP (gasta más de 10,000)
INSERT INTO facturas (folio, monto, id_cliente) VALUES ('F-003', 5000.00, 3);
INSERT INTO facturas (folio, monto, id_cliente) VALUES ('F-004', 8000.00, 3);