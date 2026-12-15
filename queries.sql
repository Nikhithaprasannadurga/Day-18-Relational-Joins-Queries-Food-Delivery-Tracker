-- INNER JOIN: only orders with matching customer and restaurant.
SELECT o.order_id, c.customer_name, r.restaurant_name, o.order_value
FROM orders AS o
INNER JOIN customers AS c ON c.customer_id = o.customer_id
INNER JOIN restaurants AS r ON r.restaurant_id = o.restaurant_id;

-- LEFT JOIN: retain every customer, including customers with no orders.
SELECT c.customer_id, c.customer_name, COUNT(o.order_id) AS order_count,
       COALESCE(SUM(o.order_value), 0) AS total_spend
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name;

-- RIGHT JOIN equivalent (portable): swap table order and use LEFT JOIN.
SELECT o.order_id, r.restaurant_id, r.restaurant_name
FROM restaurants AS r
LEFT JOIN orders AS o ON o.restaurant_id = r.restaurant_id;

-- FULL OUTER JOIN equivalent (portable): LEFT JOIN + unmatched right rows.
SELECT c.customer_id, c.customer_name, o.order_id, o.order_value
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
UNION ALL
SELECT c.customer_id, c.customer_name, o.order_id, o.order_value
FROM orders AS o
LEFT JOIN customers AS c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;

-- Multi-table analytical join.
SELECT r.city, r.restaurant_type, o.status,
       COUNT(*) AS order_count, ROUND(SUM(o.order_value), 2) AS revenue,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders AS o
INNER JOIN restaurants AS r ON r.restaurant_id = o.restaurant_id
LEFT JOIN delivery_agents AS a ON a.agent_id = o.agent_id
GROUP BY r.city, r.restaurant_type, o.status
ORDER BY revenue DESC;
