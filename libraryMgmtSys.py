import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
from tabulate import tabulate
import sys

class LibrarySystem:

    def __init__(self):
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password= input("Enter MySQL Password: ")
            )
            self.cursor = self.conn.cursor()
            self.setup_database()
            print("System Ready.\n")
        except Error as e:
            print("Database connection failed:", e)
            sys.exit()

    def setup_database(self):
        try:
            self.cursor.execute("CREATE DATABASE IF NOT EXISTS library_db")
            self.cursor.execute("USE library_db")
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS librarian (
                    librarian_id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE,
                    password VARCHAR(100)
                )
            """)

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    student_id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100),
                    contact VARCHAR(20),
                    address VARCHAR(200),
                    max_books_allowed INT DEFAULT 3
                )
            """)

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    book_id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(150),
                    author VARCHAR(100),
                    category VARCHAR(100),
                    quantity_available INT DEFAULT 0
                )
            """)

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS issued_books (
                    issue_id INT AUTO_INCREMENT PRIMARY KEY,
                    book_id INT,
                    student_id INT,
                    issue_date DATE,
                    due_date DATE,
                    return_date DATE,
                    fine_amount DECIMAL(10,2) DEFAULT 0,
                    FOREIGN KEY (book_id) REFERENCES books(book_id) ON DELETE CASCADE,
                    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
                )
            """)

            self.cursor.execute("SELECT * FROM librarian WHERE username='admin'")
            if not self.cursor.fetchone():
                self.cursor.execute(
                    "INSERT INTO librarian (username, password) VALUES (%s,%s)",
                    ("admin", "admin123")
                )

            self.conn.commit()

        except Error as e:
            print("Database setup error:", e)
            sys.exit()

    def librarian_login(self):
        username = input("Username: ")
        password = input("Password: ")

        query = "SELECT * FROM librarian WHERE username=%s AND password=%s"
        self.cursor.execute(query, (username, password))
        if self.cursor.fetchone():
            print("Login Successful\n")
            self.librarian_menu()
        else:
            print("Invalid credentials")

    def librarian_menu(self):
        while True:
            print("\n--- Librarian Menu ---")
            print("1. Add Book")
            print("2. Update Book")
            print("3. Delete Book")
            print("4. View Books")
            print("5. Register Student")
            print("6. View Students")
            print("7. Issue Book")
            print("8. Return Book")
            print("9. View Issued Books")
            print("10. View Overdue Books")
            print("0. Logout")

            choice = input("Choice: ")

            if choice == "1": self.add_book()
            elif choice == "2": self.update_book()
            elif choice == "3": self.delete_book()
            elif choice == "4": self.view_books()
            elif choice == "5": self.register_student()
            elif choice == "6": self.view_students()
            elif choice == "7": self.issue_book()
            elif choice == "8": self.return_book()
            elif choice == "9": self.view_issued_books()
            elif choice == "10": self.view_overdue_books()
            elif choice == "0": break
            else: print("Invalid choice")

    def add_book(self):
        title = input("Title: ")
        author = input("Author: ")
        category = input("Category: ")
        try:
            quantity = int(input("Quantity: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            return

        self.cursor.execute(
            "INSERT INTO books (title,author,category,quantity_available) VALUES (%s,%s,%s,%s)",
            (title, author, category, quantity)
        )
        self.conn.commit()
        print("Book Added")

    def update_book(self):
        try:
            book_id = int(input("Book ID: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            return
        try:
            quantity = int(input("New Quantity: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            return
        self.cursor.execute(
            "UPDATE books SET quantity_available=%s WHERE book_id=%s",
            (quantity, book_id)
        )
        self.conn.commit()
        print("Book Updated")

    def delete_book(self):
        try:
            book_id = int(input("Book ID: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            return
        self.cursor.execute("DELETE FROM books WHERE book_id=%s", (book_id,))
        self.conn.commit()
        print("Book Deleted")

    def view_books(self):
        self.cursor.execute("SELECT * FROM books")
        rows = self.cursor.fetchall()

        if rows:
            headers = ["Book ID", "Title", "Author", "Category", "Quantity"]
            print(tabulate(rows, headers=headers, tablefmt="grid"))
        else:
            print("No books available.")


    def register_student(self):
        name = input("Name: ")
        contact = input("Contact: ")
        address = input("Address: ")
        try:
            max_books = int(input("Max Books Allowed: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            return

        self.cursor.execute(
            "INSERT INTO students (name,contact,address,max_books_allowed) VALUES (%s,%s,%s,%s)",
            (name, contact, address, max_books)
        )
        self.conn.commit()
        print("Student Registered")

    def view_students(self):
        self.cursor.execute("SELECT * FROM students")
        rows = self.cursor.fetchall()

        if rows:
            headers = ["Student ID", "Name", "Contact", "Address", "Max Books"]
            print(tabulate(rows, headers=headers, tablefmt="grid"))
        else:
            print("No students found.")


    def issue_book(self):
        try:
            book_id = int(input("Book ID: "))
            student_id = int(input("Student ID: "))
        except ValueError:
            print("Invalid input. Must be numbers.")
            return

        try:
            self.cursor.execute("SELECT quantity_available FROM books WHERE book_id=%s", (book_id,))
            book = self.cursor.fetchone()

            if not book or book[0] <= 0:
                print("Book not available")
                return

            self.cursor.execute(
                "SELECT COUNT(*) FROM issued_books WHERE student_id=%s AND return_date IS NULL",
                (student_id,)
            )
            issued_count = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT max_books_allowed FROM students WHERE student_id=%s", (student_id,))
            member = self.cursor.fetchone()

            if not member:
                print("Student not found")
                return

            if issued_count >= member[0]:
                print("Student reached maximum limit")
                return

            issue_date = datetime.now().date()
            due_date = issue_date + timedelta(days=7)

            self.conn.start_transaction()

            self.cursor.execute("""
                INSERT INTO issued_books (book_id,student_id,issue_date,due_date)
                VALUES (%s,%s,%s,%s)
            """, (book_id, student_id, issue_date, due_date))

            self.cursor.execute(
                "UPDATE books SET quantity_available=quantity_available-1 WHERE book_id=%s",
                (book_id,)
            )

            self.conn.commit()
            print("Book Issued Successfully")

        except Error as e:
            self.conn.rollback()
            print("Error issuing book:", e)


    def return_book(self):
        try:
            issue_id = int(input("Issue ID: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            return

        try:
            self.cursor.execute(
                "SELECT book_id,due_date FROM issued_books WHERE issue_id=%s AND return_date IS NULL",
                (issue_id,)
            )
            record = self.cursor.fetchone()

            if not record:
                print("Invalid Issue ID")
                return

            book_id, due_date = record
            return_date = datetime.now().date()
            fine = 0

            if return_date > due_date:
                late_days = (return_date - due_date).days
                fine = late_days * 5

            self.conn.start_transaction()

            self.cursor.execute("""
                UPDATE issued_books
                SET return_date=%s,fine_amount=%s
                WHERE issue_id=%s
            """, (return_date, fine, issue_id))

            self.cursor.execute(
                "UPDATE books SET quantity_available=quantity_available+1 WHERE book_id=%s",
                (book_id,)
            )

            self.conn.commit()
            print(f"Book Returned. Fine = ₹{fine}")

        except Error as e:
            self.conn.rollback()
            print("Error returning book:", e)


    def view_issued_books(self):
        self.cursor.execute("SELECT * FROM issued_books")
        rows = self.cursor.fetchall()

        if rows:
            headers = [
                "Issue ID",
                "Book ID",
                "Student ID",
                "Issue Date",
                "Due Date",
                "Return Date",
                "Fine Amount"
            ]
            print(tabulate(rows, headers=headers, tablefmt="grid"))
        else:
            print("No issued records found.")


    def view_overdue_books(self):
        today = datetime.now().date()

        self.cursor.execute("""
            SELECT * FROM issued_books
            WHERE due_date < %s AND return_date IS NULL
        """, (today,))

        rows = self.cursor.fetchall()

        if rows:
            headers = [
                "Issue ID",
                "Book ID",
                "Student ID",
                "Issue Date",
                "Due Date",
                "Return Date",
                "Fine Amount"
            ]
            print(tabulate(rows, headers=headers, tablefmt="grid"))
        else:
            print("No overdue books.")


    def student_login(self):
        try:
            student_id = int(input("Enter Student ID: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            return
        self.cursor.execute("SELECT * FROM students WHERE student_id=%s", (student_id,))
        if self.cursor.fetchone():
            self.student_menu(student_id)
        else:
            print("Invalid Student ID")

    def student_menu(self, student_id):
        while True:
            print("\n--- Student Menu ---")
            print("1. View Books")
            print("2. Search Book")
            print("3. View My Issued Books")
            print("0. Logout")

            choice = input("Choice: ")

            if choice == "1":
                self.view_books()
            elif choice == "2":
                keyword = input("Keyword: ")
                self.cursor.execute("""
                    SELECT * FROM books
                    WHERE title LIKE %s OR author LIKE %s OR category LIKE %s
                """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

                rows = self.cursor.fetchall()

                if rows:
                    headers = ["Book ID", "Title", "Author", "Category", "Quantity"]
                    print(tabulate(rows, headers=headers, tablefmt="grid"))
                else:
                    print("No matching books found.")

            elif choice == "3":
                self.cursor.execute(
                    "SELECT * FROM issued_books WHERE student_id=%s",
                    (student_id,)
                )
                rows = self.cursor.fetchall()

                if rows:
                    headers = [
                        "Issue ID",
                        "Book ID",
                        "Student ID",
                        "Issue Date",
                        "Due Date",
                        "Return Date",
                        "Fine Amount"
                    ]
                    print(tabulate(rows, headers=headers, tablefmt="grid"))
                else:
                    print("No books issued.")

            elif choice == "0":
                break
            else:
                print("Invalid choice")


    def close(self):
        self.cursor.close()
        self.conn.close()
        print("Connection Closed")


if __name__ == "__main__":
    system = LibrarySystem()

    while True:
        print("\n===== Library Management System =====")
        print("1. Librarian")
        print("2. Student")
        print("0. Exit")

        role = input("Select Role: ")

        if role == "1":
            system.librarian_login()
        elif role == "2":
            system.student_login()
        elif role == "0":
            system.close()
            break
        else:
            print("Invalid Option")
