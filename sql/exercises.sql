SELECT * FROM expenses;

-- 1. The 3 biggest expenses. Show note and amount, largest first.
SELECT note, amount
FROM expenses
ORDER BY amount DESC
LIMIT 3;


-- 2. Expenses of 200 or more, from December 2026 on. Show note, amount, spent_on.
SELECT note, amount, spent_on
FROM expenses
WHERE amount >= 200 AND spent_on >= '2026-12-01';


-- 3. One row with: number of expenses, total, average (rounded to 2 decimals), largest amount.
SELECT COUNT(*), SUM(amount), ROUND(AVG(amount), 2), MAX(amount)
FROM expenses;


-- 4. Total amount per category_id.
SELECT category_id, SUM(amount)
FROM expenses
GROUP BY category_id;


-- 5. Same as 4, but show the category NAME, the number of items and the total, biggest total first.
SELECT c.name, COUNT(*) AS items, SUM(e.amount) AS total
FROM expenses e
JOIN categories c on c.id = e.category_id
GROUP BY c.name
ORDER BY total DESC;


-- 6. Same as 5, but also include categories that have no expenses (show 0, not blank).
SELECT c.name, COUNT(e.id) AS items, COALESCE(SUM(e.amount), 0) AS total
FROM categories c
LEFT JOIN expenses e ON e.category_id = c.id
GROUP BY c.name
ORDER BY total DESC;

-- 7. Only categories whose total is above 500, biggest first.
SELECT c.name, SUM(e.amount) AS total
FROM expenses e
JOIN categories c ON c.id = e.category_id
GROUP BY c.name
HAVING SUM(e.amount) > 500
ORDER BY total DESC;


-- 8. Number of expenses and total per month (like 2026-12).
SELECT strftime('%Y-%m', spent_on) AS month, COUNT(*) AS items, SUM(amount) AS total
FROM expenses
GROUP BY month
ORDER BY month;

