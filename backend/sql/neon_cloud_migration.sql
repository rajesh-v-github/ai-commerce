-- ============================================================================
-- OfficeGear AI Commerce — Neon Serverless PostgreSQL Full Schema & Data Migration
-- Target Org:     org-steep-queen-19800619
-- Target Project: super-boat-75697294 (branch: production)
-- Idempotent:     Safe to execute in Neon Console SQL Editor or via psql
-- ============================================================================

BEGIN;

CREATE TABLE IF NOT EXISTS alembic_version (
    version_num VARCHAR(32) NOT NULL PRIMARY KEY
);
DELETE FROM alembic_version;
INSERT INTO alembic_version (version_num) VALUES ('8f3c91a4b201') ON CONFLICT DO NOTHING;

CREATE TABLE IF NOT EXISTS products (
	id SERIAL NOT NULL, 
	name VARCHAR, 
	description VARCHAR, 
	category VARCHAR, 
	stock INTEGER, 
	price NUMERIC(10, 2), 
	brand VARCHAR, 
	sku VARCHAR, 
	image_url VARCHAR, 
	low_stock_threshold INTEGER DEFAULT 10 NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	specifications TEXT, 
	target_audience VARCHAR, 
	created_at TIMESTAMP WITHOUT TIME ZONE, 
	updated_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	UNIQUE (sku)
);

CREATE TABLE IF NOT EXISTS users (
	id SERIAL NOT NULL, 
	username VARCHAR, 
	password_hash VARCHAR, 
	role VARCHAR, 
	full_name VARCHAR, 
	email VARCHAR, 
	phone VARCHAR, 
	shipping_address TEXT, 
	billing_address TEXT, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	UNIQUE (username)
);
CREATE INDEX IF NOT EXISTS ix_users_email ON users (email);

CREATE TABLE IF NOT EXISTS cart_items (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_cart_items_user_product UNIQUE (user_id, product_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
CREATE INDEX IF NOT EXISTS ix_cart_items_user_id ON cart_items (user_id);

CREATE TABLE IF NOT EXISTS orders (
	id SERIAL NOT NULL, 
	order_number VARCHAR, 
	customer_id INTEGER, 
	customer_name VARCHAR, 
	status VARCHAR, 
	total_amount NUMERIC(10, 2), 
	idempotency_key VARCHAR NOT NULL, 
	subtotal_amount NUMERIC(10, 2), 
	shipping_amount NUMERIC(10, 2), 
	tax_amount NUMERIC(10, 2), 
	payment_method VARCHAR, 
	payment_status VARCHAR, 
	payment_reference VARCHAR, 
	shipping_full_name VARCHAR, 
	shipping_email VARCHAR, 
	shipping_phone VARCHAR, 
	shipping_address TEXT, 
	billing_address TEXT, 
	notes TEXT, 
	created_at TIMESTAMP WITHOUT TIME ZONE, 
	updated_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	UNIQUE (order_number), 
	FOREIGN KEY(customer_id) REFERENCES users (id), 
	UNIQUE (idempotency_key)
);

CREATE TABLE IF NOT EXISTS tickets (
	id SERIAL NOT NULL, 
	"TicketNumber" VARCHAR, 
	user_id INTEGER, 
	subject VARCHAR, 
	description VARCHAR, 
	status VARCHAR, 
	priority VARCHAR, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_tickets_ticket_number ON tickets ("TicketNumber");

CREATE TABLE IF NOT EXISTS order_items (
	id SERIAL NOT NULL, 
	order_id INTEGER, 
	product_id INTEGER, 
	product_name VARCHAR, 
	quantity INTEGER, 
	unit_price NUMERIC(10, 2), 
	PRIMARY KEY (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id)
);

CREATE TABLE IF NOT EXISTS order_status_history (
	id SERIAL NOT NULL, 
	order_id INTEGER NOT NULL, 
	changed_by_user_id INTEGER, 
	old_status VARCHAR, 
	new_status VARCHAR NOT NULL, 
	note VARCHAR, 
	changed_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(changed_by_user_id) REFERENCES users (id)
);
CREATE INDEX IF NOT EXISTS ix_order_status_history_order_id ON order_status_history (order_id);

CREATE TABLE IF NOT EXISTS ticket_messages (
	id SERIAL NOT NULL, 
	ticket_id INTEGER, 
	user_id INTEGER, 
	message VARCHAR, 
	created_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(ticket_id) REFERENCES tickets (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE IF NOT EXISTS ticket_status_history (
	id SERIAL NOT NULL, 
	ticket_id INTEGER, 
	changed_by_user_id INTEGER, 
	old_status VARCHAR, 
	new_status VARCHAR, 
	changed_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(ticket_id) REFERENCES tickets (id), 
	FOREIGN KEY(changed_by_user_id) REFERENCES users (id)
);

-- Data for users (11 rows)
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (1, 'customer1', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 1', 'customer1@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (2, 'customer2', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (3, 'customer3', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 3', 'customer3@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (4, 'customer4', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 4', 'customer4@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (5, 'customer5', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 5', 'customer5@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (6, 'customer6', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 6', 'customer6@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (7, 'customer7', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 7', 'customer7@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (8, 'customer8', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 8', 'customer8@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (9, 'customer9', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 9', 'customer9@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (10, 'customer10', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'customer', 'Demo Customer 10', 'customer10@example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO users (id, username, password_hash, role, full_name, email, phone, shipping_address, billing_address, is_active, created_at) VALUES (11, 'support1', '$2b$12$ohIjWB.LZhIOpe0fX7c7he9hm8XoW71liUX0KkZV.CCx99SlGcAF.', 'support', 'OfficeGear Support Executive', 'support1@officegear.example.com', NULL, NULL, NULL, TRUE, '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;

-- Data for products (15 rows)
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (1, 'Wireless Earbuds', 'Bluetooth earbuds with noise cancellation', 'Audio', 40, 2499.00, 'OfficeGear Audio', 'OG-AUD-001', '/product-images/wireless-earbuds.jpg', 10, TRUE, 'Connectivity: Bluetooth wireless | Feature: Active noise cancellation | Form factor: In-ear earbuds with charging case', 'Commuters, remote professionals, and everyday listeners', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (2, 'Bluetooth Speaker', 'Portable bluetooth speaker', 'Audio', 20, 2999.00, 'OfficeGear Audio', 'OG-AUD-002', '/product-images/bluetooth-speaker.jpg', 10, TRUE, 'Connectivity: Bluetooth wireless | Design: Compact portable speaker | Controls: Integrated top playback controls', 'Home listeners, travelers, and small gatherings', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (3, 'Gaming Mouse', 'RGB gaming mouse', 'Gaming Accessories', 50, 1499.00, 'OfficeGear Gaming', 'OG-GAM-003', '/product-images/gaming-mouse.jpg', 10, TRUE, 'Lighting: Customizable RGB accent lighting | Form factor: Ergonomic right-hand mouse | Use case: Gaming & precision input', 'PC gamers and precision desktop users', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (4, 'Mechanical Keyboard', 'Gaming mechanical keyboard', 'Gaming Accessories', 30, 3499.00, 'OfficeGear Gaming', 'OG-GAM-004', '/product-images/mechanical-keyboard.jpg', 10, TRUE, 'Switch type: Tactile mechanical switches | Backlighting: Illuminated keycaps | Use case: Gaming and high-speed typing', 'Gamers, developers, and tactile typing enthusiasts', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (5, 'Laptop Backpack', 'Business laptop backpack', 'Laptop Bags & Cases', 25, 1999.00, 'OfficeGear Carry', 'OG-BAG-005', '/product-images/laptop-backpack.jpg', 10, TRUE, 'Compartments: Padded laptop sleeve and organizer pockets | Style: Structured business backpack | Carry: Padded shoulder straps', 'Business travelers, hybrid workers, and students', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (6, 'USB-C Hub', '7-in-1 USB-C Hub', 'Computer Accessories', 15, 2499.00, 'OfficeGear Connect', 'OG-ACC-006', '/product-images/usb-c-hub.jpg', 10, TRUE, 'Ports: 7-in-1 multiport USB-C expansion hub | Host interface: USB Type-C | Enclosure: Compact aluminum housing', 'Laptop users expanding ports at desk or on the go', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (7, 'Webcam HD', '1080P conference webcam', 'Webcams & Video Conferencing', 18, 3299.00, 'OfficeGear Vision', 'OG-WEB-007', '/product-images/webcam-hd.jpg', 10, TRUE, 'Resolution: 1080P HD video | Mounting: Monitor and desktop clip mount | Primary use: Video conferencing', 'Remote teams, educators, and video conference hosts', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (8, 'Wireless Keyboard', 'Wireless office keyboard', 'Keyboards & Mice', 35, 1799.00, 'OfficeGear Work', 'OG-KBM-008', '/product-images/wireless-keyboard.jpg', 10, TRUE, 'Connectivity: Cordless wireless | Profile: Slim low-profile office layout | Key feel: Quiet scissor-style keys', 'Office professionals and clean-desk setups', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (9, 'Wireless Mouse', 'Office wireless mouse', 'Keyboards & Mice', 45, 999.00, 'OfficeGear Work', 'OG-KBM-009', '/product-images/wireless-mouse.jpg', 10, TRUE, 'Connectivity: Wireless | Shape: Contoured office ergonomics | Scroll: Precision scroll wheel', 'Office and mobile laptop productivity users', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (10, 'Laptop Pro 14', 'Business productivity laptop', 'Laptops', 12, 49999.00, 'OfficeGear Compute', 'OG-LAP-010', '/product-images/laptop-pro-14.jpg', 10, TRUE, 'Display class: 14-inch form factor | Category: Business productivity notebook | Chassis: Slim portable profile', 'Executives, software engineers, and business professionals', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (11, 'Gaming Laptop X', 'High performance gaming laptop', 'Laptops', 4, 89999.00, 'OfficeGear Gaming', 'OG-LAP-011', '/product-images/gaming-laptop-x.svg', 10, TRUE, 'Class: High-performance gaming notebook | Keyboard: Illuminated gaming deck | Thermal design: Performance vented chassis', 'Enthusiast gamers and demanding creative workloads', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (12, 'Smart Watch', 'Fitness tracking smartwatch', 'Wearables', 22, 5999.00, 'OfficeGear Pulse', 'OG-WRB-012', '/product-images/smart-watch.svg', 10, TRUE, 'Category: Fitness tracking smartwatch | Display: Color touch watch face | Band: Comfort sport strap', 'Fitness-conscious users and active professionals', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (13, 'Power Bank', '20000mAh power bank', 'Power & Charging', 60, 1599.00, 'OfficeGear Volt', 'OG-PWR-013', '/product-images/power-bank.svg', 10, TRUE, 'Capacity: 20000mAh portable battery | Form factor: Travel-ready power bank | Use case: Mobile & accessory charging', 'Travelers, commuters, and multi-device mobile users', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (14, 'Bluetooth Headset', 'Call center bluetooth headset', 'Audio', 27, 3499.00, 'OfficeGear Audio', 'OG-AUD-014', '/product-images/bluetooth-headset.svg', 10, TRUE, 'Connectivity: Bluetooth wireless | Microphone: Boom voice microphone | Comfort: Padded headset headband', 'Customer support teams, call centers, and remote communicators', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO products (id, name, description, category, stock, price, brand, sku, image_url, low_stock_threshold, is_active, specifications, target_audience, created_at, updated_at) VALUES (15, 'Monitor 24', '24 inch IPS monitor', 'Monitors & Displays', 5, 9999.00, 'OfficeGear Vision', 'OG-MON-015', '/product-images/monitor-24.svg', 10, TRUE, 'Screen size: 24-inch diagonal | Panel technology: IPS display | Stand: Desktop ergonomic stand', 'Home offices, corporate desks, and dual-monitor workstations', '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;

-- Data for orders (30 rows)
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (1, 'ORD-001', 2, 'customer2', 'PROCESSING', 93597.00, 'initial-order-001', 93597.00, 0.00, 14277.51, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-001', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, NULL, '2026-11-28 06:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (2, 'ORD-002', 5, 'customer5', 'SHIPPED', 14495.00, 'initial-order-002', 14495.00, 0.00, 2211.10, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-002', 'Demo Customer 5', 'customer5@example.com', NULL, NULL, NULL, NULL, '2026-11-29 03:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (3, 'ORD-003', 4, 'customer4', 'SHIPPED', 290493.00, 'initial-order-003', 290493.00, 0.00, 44312.49, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-003', 'Demo Customer 4', 'customer4@example.com', NULL, NULL, NULL, NULL, '2026-11-30 00:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (4, 'ORD-004', 2, 'customer2', 'PROCESSING', 2997.00, 'initial-order-004', 2997.00, 0.00, 457.17, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-004', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, NULL, '2026-11-30 21:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (5, 'ORD-005', 10, 'customer10', 'CANCELLED', 2998.00, 'initial-order-005', 2998.00, 0.00, 457.32, 'MOCK_CARD', 'REFUNDED', 'MOCK-SEED-ORD-005', 'Demo Customer 10', 'customer10@example.com', NULL, NULL, NULL, NULL, '2026-11-18 18:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (6, 'ORD-006', 1, 'customer1', 'PROCESSING', 275994.00, 'initial-order-006', 275994.00, 0.00, 42100.78, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-006', 'Demo Customer 1', 'customer1@example.com', NULL, NULL, NULL, NULL, '2026-11-20 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (7, 'ORD-007', 2, 'customer2', 'SHIPPED', 179998.00, 'initial-order-007', 179998.00, 0.00, 27457.32, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-007', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, NULL, '2026-11-21 06:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (8, 'ORD-008', 4, 'customer4', 'PROCESSING', 3499.00, 'initial-order-008', 3499.00, 0.00, 533.75, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-008', 'Demo Customer 4', 'customer4@example.com', NULL, NULL, NULL, NULL, '2026-11-22 03:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (9, 'ORD-009', 9, 'customer9', 'SHIPPED', 5298.00, 'initial-order-009', 5298.00, 0.00, 808.17, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-009', 'Demo Customer 9', 'customer9@example.com', NULL, NULL, NULL, NULL, '2026-11-23 00:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (10, 'ORD-010', 9, 'customer9', 'CANCELLED', 32994.00, 'initial-order-010', 32994.00, 0.00, 5032.98, 'MOCK_CARD', 'REFUNDED', 'MOCK-SEED-ORD-010', 'Demo Customer 9', 'customer9@example.com', NULL, NULL, NULL, NULL, '2026-11-23 21:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (11, 'ORD-011', 4, 'customer4', 'CANCELLED', 109997.00, 'initial-order-011', 109997.00, 0.00, 16779.20, 'MOCK_CARD', 'REFUNDED', 'MOCK-SEED-ORD-011', 'Demo Customer 4', 'customer4@example.com', NULL, NULL, NULL, NULL, '2026-11-24 18:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (12, 'ORD-012', 10, 'customer10', 'DELIVERED', 14994.00, 'initial-order-012', 14994.00, 0.00, 2287.22, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-012', 'Demo Customer 10', 'customer10@example.com', NULL, NULL, NULL, NULL, '2026-11-26 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (13, 'ORD-013', 1, 'customer1', 'SHIPPED', 121993.00, 'initial-order-013', 121993.00, 0.00, 18609.10, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-013', 'Demo Customer 1', 'customer1@example.com', NULL, NULL, NULL, NULL, '2026-11-27 06:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (14, 'ORD-014', 7, 'customer7', 'DELIVERED', 13495.00, 'initial-order-014', 13495.00, 0.00, 2058.56, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-014', 'Demo Customer 7', 'customer7@example.com', NULL, NULL, NULL, NULL, '2026-11-28 03:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (15, 'ORD-015', 5, 'customer5', 'SHIPPED', 1599.00, 'initial-order-015', 1599.00, 0.00, 243.92, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-015', 'Demo Customer 5', 'customer5@example.com', NULL, NULL, NULL, NULL, '2026-11-29 00:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (16, 'ORD-016', 4, 'customer4', 'DELIVERED', 4497.00, 'initial-order-016', 4497.00, 0.00, 685.98, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-016', 'Demo Customer 4', 'customer4@example.com', NULL, NULL, NULL, NULL, '2026-11-29 21:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (17, 'ORD-017', 2, 'customer2', 'PROCESSING', 4797.00, 'initial-order-017', 4797.00, 0.00, 731.75, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-017', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, NULL, '2026-11-30 18:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (18, 'ORD-018', 7, 'customer7', 'PROCESSING', 105996.00, 'initial-order-018', 105996.00, 0.00, 16168.88, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-018', 'Demo Customer 7', 'customer7@example.com', NULL, NULL, NULL, NULL, '2026-11-19 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (19, 'ORD-019', 6, 'customer6', 'DELIVERED', 12393.00, 'initial-order-019', 12393.00, 0.00, 1890.46, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-019', 'Demo Customer 6', 'customer6@example.com', NULL, NULL, NULL, NULL, '2026-11-20 06:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (20, 'ORD-020', 10, 'customer10', 'DELIVERED', 277993.00, 'initial-order-020', 277993.00, 0.00, 42405.71, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-020', 'Demo Customer 10', 'customer10@example.com', NULL, NULL, NULL, NULL, '2026-11-21 03:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (21, 'ORD-021', 1, 'customer1', 'CANCELLED', 3998.00, 'initial-order-021', 3998.00, 0.00, 609.86, 'MOCK_CARD', 'REFUNDED', 'MOCK-SEED-ORD-021', 'Demo Customer 1', 'customer1@example.com', NULL, NULL, NULL, NULL, '2026-11-22 00:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (22, 'ORD-022', 9, 'customer9', 'PROCESSING', 1799.00, 'initial-order-022', 1799.00, 0.00, 274.42, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-022', 'Demo Customer 9', 'customer9@example.com', NULL, NULL, NULL, NULL, '2026-11-22 21:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (23, 'ORD-023', 7, 'customer7', 'PROCESSING', 41993.00, 'initial-order-023', 41993.00, 0.00, 6405.71, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-023', 'Demo Customer 7', 'customer7@example.com', NULL, NULL, NULL, NULL, '2026-11-23 18:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (24, 'ORD-024', 9, 'customer9', 'DELIVERED', 10497.00, 'initial-order-024', 10497.00, 0.00, 1601.24, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-024', 'Demo Customer 9', 'customer9@example.com', NULL, NULL, NULL, NULL, '2026-11-25 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (25, 'ORD-025', 10, 'customer10', 'DELIVERED', 280494.00, 'initial-order-025', 280494.00, 0.00, 42787.22, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-025', 'Demo Customer 10', 'customer10@example.com', NULL, NULL, NULL, NULL, '2026-11-26 06:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (26, 'ORD-026', 10, 'customer10', 'SHIPPED', 2998.00, 'initial-order-026', 2998.00, 0.00, 457.32, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-026', 'Demo Customer 10', 'customer10@example.com', NULL, NULL, NULL, NULL, '2026-11-27 03:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (27, 'ORD-027', 2, 'customer2', 'PROCESSING', 2997.00, 'initial-order-027', 2997.00, 0.00, 457.17, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-027', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, NULL, '2026-11-28 00:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (28, 'ORD-028', 4, 'customer4', 'DELIVERED', 99998.00, 'initial-order-028', 99998.00, 0.00, 15253.93, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-028', 'Demo Customer 4', 'customer4@example.com', NULL, NULL, NULL, NULL, '2026-11-28 21:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (29, 'ORD-029', 2, 'customer2', 'SHIPPED', 10996.00, 'initial-order-029', 10996.00, 0.00, 1677.36, 'MOCK_CARD', 'PAID', 'MOCK-SEED-ORD-029', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, NULL, '2026-11-29 18:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO orders (id, order_number, customer_id, customer_name, status, total_amount, idempotency_key, subtotal_amount, shipping_amount, tax_amount, payment_method, payment_status, payment_reference, shipping_full_name, shipping_email, shipping_phone, shipping_address, billing_address, notes, created_at, updated_at) VALUES (30, 'ORD-030', 2, 'customer2', 'CANCELLED', 2499.00, 'initial-order-030', 2499.00, 0.00, 381.20, 'MOCK_CARD', 'REFUNDED', 'MOCK-SEED-ORD-030', 'Demo Customer 2', 'customer2@example.com', NULL, NULL, NULL, NULL, '2026-12-01 09:52:37', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;

-- Data for order_items (52 rows)
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (1, 1, 8, 'Wireless Keyboard', 2, 1799.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (2, 1, 11, 'Gaming Laptop X', 1, 89999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (3, 2, 6, 'USB-C Hub', 3, 2499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (4, 2, 4, 'Mechanical Keyboard', 2, 3499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (5, 3, 15, 'Monitor 24', 1, 9999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (6, 3, 11, 'Gaming Laptop X', 3, 89999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (7, 3, 14, 'Bluetooth Headset', 3, 3499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (8, 4, 9, 'Wireless Mouse', 3, 999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (9, 5, 3, 'Gaming Mouse', 2, 1499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (10, 6, 5, 'Laptop Backpack', 3, 1999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (11, 6, 11, 'Gaming Laptop X', 3, 89999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (12, 7, 11, 'Gaming Laptop X', 2, 89999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (13, 8, 4, 'Mechanical Keyboard', 1, 3499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (14, 9, 7, 'Webcam HD', 1, 3299.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (15, 9, 5, 'Laptop Backpack', 1, 1999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (16, 10, 15, 'Monitor 24', 1, 9999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (17, 10, 12, 'Smart Watch', 3, 5999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (18, 10, 6, 'USB-C Hub', 2, 2499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (19, 11, 15, 'Monitor 24', 2, 9999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (20, 11, 11, 'Gaming Laptop X', 1, 89999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (21, 12, 3, 'Gaming Mouse', 3, 1499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (22, 12, 4, 'Mechanical Keyboard', 3, 3499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (23, 13, 5, 'Laptop Backpack', 2, 1999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (24, 13, 12, 'Smart Watch', 3, 5999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (25, 13, 10, 'Laptop Pro 14', 2, 49999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (26, 14, 4, 'Mechanical Keyboard', 3, 3499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (27, 14, 3, 'Gaming Mouse', 2, 1499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (28, 15, 13, 'Power Bank', 1, 1599.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (29, 16, 3, 'Gaming Mouse', 3, 1499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (30, 17, 13, 'Power Bank', 3, 1599.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (31, 18, 10, 'Laptop Pro 14', 2, 49999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (32, 18, 2, 'Bluetooth Speaker', 2, 2999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (33, 19, 8, 'Wireless Keyboard', 3, 1799.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (34, 19, 9, 'Wireless Mouse', 1, 999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (35, 19, 5, 'Laptop Backpack', 3, 1999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (36, 20, 2, 'Bluetooth Speaker', 2, 2999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (37, 20, 11, 'Gaming Laptop X', 3, 89999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (38, 20, 9, 'Wireless Mouse', 2, 999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (39, 21, 5, 'Laptop Backpack', 2, 1999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (40, 22, 8, 'Wireless Keyboard', 1, 1799.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (41, 23, 15, 'Monitor 24', 3, 9999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (42, 23, 12, 'Smart Watch', 1, 5999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (43, 23, 5, 'Laptop Backpack', 3, 1999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (44, 24, 14, 'Bluetooth Headset', 3, 3499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (45, 25, 14, 'Bluetooth Headset', 3, 3499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (46, 25, 11, 'Gaming Laptop X', 3, 89999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (47, 26, 3, 'Gaming Mouse', 2, 1499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (48, 27, 9, 'Wireless Mouse', 3, 999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (49, 28, 10, 'Laptop Pro 14', 2, 49999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (50, 29, 1, 'Wireless Earbuds', 2, 2499.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (51, 29, 2, 'Bluetooth Speaker', 2, 2999.00) ON CONFLICT DO NOTHING;
INSERT INTO order_items (id, order_id, product_id, product_name, quantity, unit_price) VALUES (52, 30, 1, 'Wireless Earbuds', 1, 2499.00) ON CONFLICT DO NOTHING;

-- Data for order_status_history (30 rows)
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (1, 1, 2, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-28 06:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (2, 2, 5, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-29 03:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (3, 3, 4, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-30 00:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (4, 4, 2, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-30 21:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (5, 5, 10, NULL, 'CANCELLED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-18 18:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (6, 6, 1, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-20 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (7, 7, 2, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-21 06:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (8, 8, 4, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-22 03:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (9, 9, 9, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-23 00:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (10, 10, 9, NULL, 'CANCELLED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-23 21:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (11, 11, 4, NULL, 'CANCELLED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-24 18:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (12, 12, 10, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-26 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (13, 13, 1, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-27 06:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (14, 14, 7, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-28 03:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (15, 15, 5, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-29 00:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (16, 16, 4, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-29 21:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (17, 17, 2, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-30 18:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (18, 18, 7, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-19 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (19, 19, 6, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-20 06:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (20, 20, 10, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-21 03:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (21, 21, 1, NULL, 'CANCELLED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-22 00:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (22, 22, 9, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-22 21:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (23, 23, 7, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-23 18:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (24, 24, 9, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-25 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (25, 25, 10, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-26 06:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (26, 26, 10, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-27 03:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (27, 27, 2, NULL, 'PROCESSING', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-28 00:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (28, 28, 4, NULL, 'DELIVERED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-28 21:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (29, 29, 2, NULL, 'SHIPPED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-11-29 18:52:37') ON CONFLICT DO NOTHING;
INSERT INTO order_status_history (id, order_id, changed_by_user_id, old_status, new_status, note, changed_at) VALUES (30, 30, 2, NULL, 'CANCELLED', 'Historical order imported into OfficeGear fulfillment ledger', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;

-- Data for tickets (24 rows)
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (1, 'TKT-001', 1, 'Received damaged item', 'The product arrived damaged.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (2, 'TKT-002', 1, 'Package missing items', 'An item is missing from my package.', 'RESOLVED', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (3, 'TKT-003', 1, 'Return request', 'I would like to return an item.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (4, 'TKT-004', 2, 'Return request', 'I would like to return an item.', 'RESOLVED', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (5, 'TKT-005', 3, 'Payment issue', 'I have a question about a payment for my order.', 'RESOLVED', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (6, 'TKT-006', 4, 'Delivery tracking issue', 'The tracking information has not changed.', 'RESOLVED', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (7, 'TKT-007', 4, 'Wrong product delivered', 'I received a different product from the one I ordered.', 'IN_PROGRESS', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (8, 'TKT-008', 4, 'Discount not applied', 'A discount was not applied to my order.', 'IN_PROGRESS', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (9, 'TKT-009', 5, 'Address update request', 'I need help updating my delivery address.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (10, 'TKT-010', 5, 'Return request', 'I would like to return an item.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (11, 'TKT-011', 5, 'Discount not applied', 'A discount was not applied to my order.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (12, 'TKT-012', 6, 'Address update request', 'I need help updating my delivery address.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (13, 'TKT-013', 7, 'Discount not applied', 'A discount was not applied to my order.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (14, 'TKT-014', 7, 'Wrong product delivered', 'I received a different product from the one I ordered.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (15, 'TKT-015', 7, 'Package missing items', 'An item is missing from my package.', 'RESOLVED', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (16, 'TKT-016', 8, 'Order delayed', 'My order has not arrived yet.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (17, 'TKT-017', 8, 'Wrong product delivered', 'I received a different product from the one I ordered.', 'IN_PROGRESS', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (18, 'TKT-018', 8, 'Received damaged item', 'The product arrived damaged.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (19, 'TKT-019', 9, 'Wrong product delivered', 'I received a different product from the one I ordered.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (20, 'TKT-020', 9, 'Payment issue', 'I have a question about a payment for my order.', 'RESOLVED', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (21, 'TKT-021', 9, 'Return request', 'I would like to return an item.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (22, 'TKT-022', 10, 'Package missing items', 'An item is missing from my package.', 'IN_PROGRESS', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (23, 'TKT-023', 10, 'Return request', 'I would like to return an item.', 'IN_PROGRESS', 'MEDIUM') ON CONFLICT DO NOTHING;
INSERT INTO tickets (id, "TicketNumber", user_id, subject, description, status, priority) VALUES (24, 'TKT-024', 10, 'Wrong product delivered', 'I received a different product from the one I ordered.', 'OPEN', 'MEDIUM') ON CONFLICT DO NOTHING;

-- Data for ticket_messages (48 rows)
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (1, 1, 1, 'Please help me with the damaged item.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (2, 1, 11, 'Sorry about that. We will review the issue and help with next steps.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (3, 2, 1, 'Please help me with the missing item.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (4, 2, 11, 'We will check the order contents and follow up with you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (5, 3, 1, 'Please tell me how to start a return.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (6, 3, 11, 'We will review the return request and share the next steps.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (7, 4, 2, 'Please tell me how to start a return.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (8, 4, 11, 'We will review the return request and share the next steps.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (9, 5, 3, 'Could you check the payment status?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (10, 5, 11, 'We will check the payment details and get back to you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (11, 6, 4, 'Could you check the latest tracking update?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (12, 6, 11, 'We will review the tracking information and update you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (13, 7, 4, 'Please help me resolve this order issue.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (14, 7, 11, 'We are reviewing the order details and will assist you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (15, 8, 4, 'Can you check whether the discount can be applied?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (16, 8, 11, 'We will review the order and discount details.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (17, 9, 5, 'Can you let me know whether the address can be changed?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (18, 9, 11, 'We will check whether the address can still be updated.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (19, 10, 5, 'Please tell me how to start a return.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (20, 10, 11, 'We will review the return request and share the next steps.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (21, 11, 5, 'Can you check whether the discount can be applied?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (22, 11, 11, 'We will review the order and discount details.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (23, 12, 6, 'Can you let me know whether the address can be changed?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (24, 12, 11, 'We will check whether the address can still be updated.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (25, 13, 7, 'Can you check whether the discount can be applied?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (26, 13, 11, 'We will review the order and discount details.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (27, 14, 7, 'Please help me resolve this order issue.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (28, 14, 11, 'We are reviewing the order details and will assist you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (29, 15, 7, 'Please help me with the missing item.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (30, 15, 11, 'We will check the order contents and follow up with you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (31, 16, 8, 'Could you please check the delivery status?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (32, 16, 11, 'We are checking the delivery status and will update you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (33, 17, 8, 'Please help me resolve this order issue.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (34, 17, 11, 'We are reviewing the order details and will assist you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (35, 18, 8, 'Please help me with the damaged item.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (36, 18, 11, 'Sorry about that. We will review the issue and help with next steps.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (37, 19, 9, 'Please help me resolve this order issue.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (38, 19, 11, 'We are reviewing the order details and will assist you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (39, 20, 9, 'Could you check the payment status?', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (40, 20, 11, 'We will check the payment details and get back to you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (41, 21, 9, 'Please tell me how to start a return.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (42, 21, 11, 'We will review the return request and share the next steps.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (43, 22, 10, 'Please help me with the missing item.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (44, 22, 11, 'We will check the order contents and follow up with you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (45, 23, 10, 'Please tell me how to start a return.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (46, 23, 11, 'We will review the return request and share the next steps.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (47, 24, 10, 'Please help me resolve this order issue.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;
INSERT INTO ticket_messages (id, ticket_id, user_id, message, created_at) VALUES (48, 24, 11, 'We are reviewing the order details and will assist you.', '2026-12-01 09:52:37') ON CONFLICT DO NOTHING;

SELECT setval(pg_get_serial_sequence('users', 'id'), COALESCE((SELECT MAX(id) FROM users), 1), (SELECT MAX(id) FROM users) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('products', 'id'), COALESCE((SELECT MAX(id) FROM products), 1), (SELECT MAX(id) FROM products) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('orders', 'id'), COALESCE((SELECT MAX(id) FROM orders), 1), (SELECT MAX(id) FROM orders) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('order_items', 'id'), COALESCE((SELECT MAX(id) FROM order_items), 1), (SELECT MAX(id) FROM order_items) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('order_status_history', 'id'), COALESCE((SELECT MAX(id) FROM order_status_history), 1), (SELECT MAX(id) FROM order_status_history) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('cart_items', 'id'), COALESCE((SELECT MAX(id) FROM cart_items), 1), (SELECT MAX(id) FROM cart_items) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('tickets', 'id'), COALESCE((SELECT MAX(id) FROM tickets), 1), (SELECT MAX(id) FROM tickets) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('ticket_messages', 'id'), COALESCE((SELECT MAX(id) FROM ticket_messages), 1), (SELECT MAX(id) FROM ticket_messages) IS NOT NULL);
SELECT setval(pg_get_serial_sequence('ticket_status_history', 'id'), COALESCE((SELECT MAX(id) FROM ticket_status_history), 1), (SELECT MAX(id) FROM ticket_status_history) IS NOT NULL);

COMMIT;
