CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(40) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    country VARCHAR(255)
    );

CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
    );

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    price NUMERIC(10, 2) NOT NULL CHECK(price > 0),
    stock INTEGER NOT NULL CHECK(stock >= 0),
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE RESTRICT
    );

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    status VARCHAR(100) NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'confirmed', 'cancelled', 'paid', 'shipped', 'delivered')),
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE RESTRICT
    );

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL CHECK(unit_price >= 0),
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE RESTRICT,
    UNIQUE (order_id, product_id)
    );

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    status VARCHAR(100) NOT NULL DEFAULT 'pending'
                      CHECK (status IN ('pending', 'completed', 'failed', 'refunded')),
    amount NUMERIC(10, 2) NOT NULL CHECK(amount > 0),
    payment_method VARCHAR(50) NOT NULL
                      CHECK (payment_method IN ('card', 'blik', 'bank_transfer')),
    paid_at TIMESTAMPTZ,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE RESTRICT
    );

CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
CREATE INDEX idx_payments_order_id ON payments(order_id);