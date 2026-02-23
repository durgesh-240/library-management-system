# 📚 School Library Management System

A fully offline, CLI-based School Library Management System built using Python and MySQL.

## 🔹 Features

- Automated database creation
- Librarian login system
- Student registration and management
- Book management (Add, Update, Delete)
- Book issue & return system
- Fine calculation (₹5 per day after due date)
- Transaction handling with rollback
- Tabular display using tabulate module
- Foreign key constraints for data integrity

## 🔹 Tech Stack

- Python 3
- MySQL
- mysql-connector-python
- tabulate

## 🔹 Business Rules Implemented

- A book cannot be issued if quantity is 0
- A student cannot exceed maximum allowed books
- Due date = 7 days after issue
- Fine = ₹5 per day after due date
- Quantity auto-updates on issue and return

## 🔹 How to Run

1. Install dependencies:

2. Run:

3. Enter your MySQL password when prompted.

---

## 🔹 Author

Durgesh Kushwaha
