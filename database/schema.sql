CREATE TABLE IF NOT EXISTS staff (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    schedule TEXT NOT NULL
);

-- Insert sample data
INSERT INTO staff (name, role, schedule) VALUES ('Alice Smith', 'Manager', 'Monday-Friday 9AM-5PM');
INSERT INTO staff (name, role, schedule) VALUES ('Bob Jones', 'Developer', 'Monday-Wednesday 10AM-6PM, Friday 10AM-4PM');
INSERT INTO staff (name, role, schedule) VALUES ('Charlie Davis', 'Support', 'Tuesday-Saturday 8AM-4PM');
INSERT INTO staff (name, role, schedule) VALUES ('Diana Evans', 'Designer', 'Monday, Wednesday, Friday 9AM-6PM');
