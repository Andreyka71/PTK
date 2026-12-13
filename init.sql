CREATE TABLE workshops (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    max_capacity_tons FLOAT NOT NULL
);
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(100) NOT NULL
);
CREATE TABLE plans (
    id SERIAL PRIMARY KEY,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    workshop_id INTEGER REFERENCES workshops(id),
    product_id INTEGER REFERENCES products(id),
    planned_volume_tons FLOAT NOT NULL CHECK (planned_volume_tons > 0),
    status VARCHAR(50) DEFAULT 'draft'
);
INSERT INTO workshops (name, max_capacity_tons) VALUES 
('Цех №1 (Бумагоделательный)', 5000), 
('Цех №2 (Картонажный)', 3000);
INSERT INTO products (name, type) VALUES 
('Бумага офисная А4', 'Бумага'), 
('Картон тарный', 'Картон');