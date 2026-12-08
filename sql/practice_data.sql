CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE expenses (
    id INTEGER PRIMARY KEY,
    amount REAL NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    note TEXT,
    spent_on TEXT NOT NULL
);

INSERT INTO categories (id, name) VALUES
    (1, 'food'), (2, 'transport'), (3, 'bills'),
    (4, 'shopping'), (5, 'health'), (6, 'other');

INSERT INTO expenses (id, amount, category_id, note, spent_on) VALUES
    (1, 120.50, 1, 'Lunch', '2026-12-01'),
    (2, 45.00, 2, 'Jeepney and tricycle', '2026-12-01'),
    (3, 899.00, 3, 'Internet', '2026-12-02'),
    (4, 250.75, 4, 'Notebook and pens', '2026-12-04'),
    (5, 85.00, 1, 'Coffee and pandesal', '2026-12-02'),
    (6, 60.00, 2, 'Grab ride', '2026-12-03'),
    (7, 1500.00, 5, 'Dental checkup', '2026-12-05'),
    (8, 210.25, 1, 'Dinner with friends', '2026-12-06'),
    (9, 35.00, 2, 'Jeepney', '2026-12-04'),
    (10, 499.00, 4, 'Phone case', '2026-12-06'),
    (11, 150.00, 1, 'Groceries', '2026-11-28'),
    (12, 780.00, 3, 'Electric bill', '2026-11-30');