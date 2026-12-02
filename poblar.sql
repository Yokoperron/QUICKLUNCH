-- ==========================================
-- 1. Poblar tabla Producto
-- ==========================================
INSERT INTO catalogo_producto (
    imagen,
    nombre,
    descripcion,
    precio,
    activo,
    fecha_creacion,
    fecha_actualizacion
) VALUES
    ('cazuela.jpg', 'Cazuela', 'Caldo tradicional con carne, zapallo, choclo, papa, arroz y porotos verdes.', 7500.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('chacarero.jpg', 'Chacarero', 'Sándwich en pan frica con churrasco, tomate, porotos verdes y ají verde.', 6800.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('choripan_con_platano_con_leche.jpg', 'Choripán', 'Marraqueta crujiente con longaniza a la parrilla y pebre.', 3500.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('empanadas.jpg', 'Empanadas', 'Empanada de pino horneada con carne picada, cebolla, huevo, aceituna y pasa.', 2800.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('humitas.jpg', 'Humitas', 'Pasta de choclo molido con albahaca y cebolla envuelta en hojas de choclo.', 4500.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('pastel_de_choclo.jpg', 'Pastel de choclo', 'Pino de carne y pollo cubierto con pastelera de choclo horneada en librillo de greda.', 8900.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('sopaipillas.jpg', 'Sopaipillas', 'Porción de sopaipillas pasadas o con pebre y mostaza.', 2500.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('terremoto.jpg', 'Terremoto', 'Vino pipeño con helado de piña y un toque de granadina.', 4200.00, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);

-- ==========================================
-- 2. Poblar tabla Menu
-- ==========================================
INSERT INTO catalogo_menu (fecha) VALUES
    ('2026-12-01'),
    ('2026-12-02'),
    ('2026-12-03');

-- ==========================================
-- 3. Poblar tabla MenuProducto
-- ==========================================
INSERT INTO catalogo_menuproducto (menu_id, producto_id) VALUES
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-01'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Cazuela')
    ),
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-01'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Empanadas')
    ),
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-01'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Terremoto')
    ),
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-02'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Pastel de choclo')
    ),
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-02'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Humitas')
    ),
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-02'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Sopaipillas')
    ),
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-03'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Chacarero')
    ),
    (
        (SELECT id FROM catalogo_menu WHERE fecha = '2026-12-03'),
        (SELECT id FROM catalogo_producto WHERE nombre = 'Choripán')
    );

-- ==========================================
-- 4. Poblar tabla Historial
-- ==========================================
INSERT INTO catalogo_historial (
    usuario,
    accion,
    descripcion,
    fecha
) VALUES
    ('admin', 'CREAR_PRODUCTO', 'Se creó el producto Cazuela', CURRENT_TIMESTAMP),
    ('admin', 'CREAR_PRODUCTO', 'Se creó el producto Pastel de choclo', CURRENT_TIMESTAMP),
    ('admin', 'CREAR_MENU', 'Se creó el menú para el 2026-12-01', CURRENT_TIMESTAMP);