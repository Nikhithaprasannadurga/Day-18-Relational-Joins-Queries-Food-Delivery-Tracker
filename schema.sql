PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS restaurants;
DROP TABLE IF EXISTS delivery_agents;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    city TEXT NOT NULL
);
CREATE TABLE restaurants (
    restaurant_id INTEGER PRIMARY KEY,
    restaurant_name TEXT NOT NULL,
    restaurant_type TEXT NOT NULL,
    city TEXT NOT NULL
);
CREATE TABLE delivery_agents (
    agent_id INTEGER PRIMARY KEY,
    agent_name TEXT NOT NULL,
    city TEXT NOT NULL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    restaurant_id INTEGER,
    agent_id INTEGER,
    order_date TEXT NOT NULL,
    order_value REAL NOT NULL CHECK(order_value >= 0),
    delivery_minutes INTEGER CHECK(delivery_minutes >= 0),
    status TEXT NOT NULL,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY(restaurant_id) REFERENCES restaurants(restaurant_id),
    FOREIGN KEY(agent_id) REFERENCES delivery_agents(agent_id)
);
