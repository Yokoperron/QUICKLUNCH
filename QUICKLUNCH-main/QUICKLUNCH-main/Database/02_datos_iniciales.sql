INSERT INTO auth_user
    (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
VALUES
    ('pbkdf2_sha256$1200000$AZgYtLUxFD7z7amX9RlvOk$0dMFvV4z4dBx/JVFGlv1NPMCq9UnifdTwDMpS0E7aL4=',
     1, 'admin', 'Administrador', 'QuickLunch', 'admin@quicklunch.local', 1, 1, NOW()),
    ('pbkdf2_sha256$1200000$oIm2Blr0rsZuDK4ARe3iGf$6oHl1lhq4rUhkjPun05mprWepYiRkG9XCNXf44V/FVo=',
     0, 'operador', 'Operador', 'Cocina', 'operador@quicklunch.local', 1, 1, NOW());


INSERT INTO catalogo_producto
    (nombre, descripcion, precio, activo, imagen, fecha_creacion, fecha_actualizacion)
VALUES
    ('Cazuela de vacuno',
     'Tradicional cazuela chilena con carne de vacuno, zapallo, papa, choclo y arroz.',
     5500, 1, 'productos/cazuela.jpg', NOW(), NOW()),
    ('Chacarero',
     'Sándwich de churrasco con tomate, poroto verde y ají verde en pan fresco.',
     5000, 1, 'productos/chacarero.jpg', NOW(), NOW()),
    ('Choripán con plátano con leche',
     'Choripán a la parrilla acompañado de un plátano con leche bien frío.',
     3800, 1, 'productos/choripan_con_platano_con_leche.jpg', NOW(), NOW()),
    ('Empanada de pino',
     'Empanada de pino horneada: carne, cebolla, huevo, aceituna y pasas.',
     3000, 1, 'productos/empanadas.jpg', NOW(), NOW()),
    ('Humitas',
     'Humitas caseras de choclo fresco envueltas en hoja de maíz.',
     3500, 1, 'productos/humitas.jpg', NOW(), NOW()),
    ('Pastel de choclo',
     'Pastel de choclo gratinado con pino de carne, pollo, huevo y aceituna.',
     6000, 1, 'productos/pastel_de_choclo.jpg', NOW(), NOW()),
    ('Sopaipillas',
     'Porción de sopaipillas de zapallo recién fritas, con pebre.',
     2000, 1, 'productos/sopaipillas.jpg', NOW(), NOW()),
    ('Terremoto',
     'Bebida tradicional chilena. Deshabilitado de ejemplo.',
     4000, 0, 'productos/terremoto.jpg', NOW(), NOW());


INSERT INTO catalogo_menu (fecha) VALUES (CURDATE());

SET @menu_id = LAST_INSERT_ID();


INSERT INTO catalogo_menuproducto (menu_id, producto_id)
SELECT @menu_id, id
FROM catalogo_producto
WHERE nombre IN ('Cazuela de vacuno', 'Sopaipillas', 'Empanada de pino');


SELECT username, is_staff FROM auth_user;
SELECT nombre, precio, activo FROM catalogo_producto;
