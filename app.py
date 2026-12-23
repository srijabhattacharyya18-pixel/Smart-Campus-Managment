
import streamlit as st
import sqlite3

# Page configuration
st.set_page_config(
    page_title="Digital Library Management",
    page_icon="📚",
    layout="wide"
)

# Database connection
conn = sqlite3.connect("library.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    status TEXT DEFAULT 'Available',
    borrower TEXT DEFAULT ''
)
""")
conn.commit()
# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll TEXT UNIQUE NOT NULL,
    department TEXT NOT NULL
)
""")
# Add issue date and due date columns
columns = [
    ("issue_date", "TEXT"),
    ("due_date", "TEXT")
]

existing_columns = [
    column[1] for column in cursor.execute(
        "PRAGMA table_info(books)"
    ).fetchall()
]

for column_name, column_type in columns:
    if column_name not in existing_columns:
        cursor.execute(
            f"ALTER TABLE books ADD COLUMN {column_name} {column_type}"
        )

conn.commit()
# Custom design
st.markdown("""
<style>
.stApp {
    background-color: #f4f6fb;
}
h1 {
    color: #243b64;
}
div[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("📚 Digital Library")
menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Book",
        "Search Books",
        "Issue Book",
        "Return Book",
        "Book Records",
        "Register Student",
        "View Students"
    ]
)

st.title("📚 Digital Library Management System")
st.write("Manage your library books easily in one place.")

# Dashboard
if menu == "Dashboard":
    st.subheader("Library Dashboard")

    total = cursor.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    available = cursor.execute(
        "SELECT COUNT(*) FROM books WHERE status='Available'"
    ).fetchone()[0]

    issued = cursor.execute(
        "SELECT COUNT(*) FROM books WHERE status='Issued'"
    ).fetchone()[0]

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Books", total)
    col2.metric("Available Books", available)
    col3.metric("Issued Books", issued)

    st.info("Welcome! Use the sidebar to manage your library.")

# Add Book
elif menu == "Add Book":
    st.subheader("Add a New Book")

    with st.form("add_book_form"):
        title = st.text_input("Book Title")
        author = st.text_input("Author Name")
        submitted = st.form_submit_button("Add Book")

        if submitted:
            if title.strip() and author.strip():
                cursor.execute(
                    "INSERT INTO books (title, author) VALUES (?, ?)",
                    (title.strip(), author.strip())
                )
                conn.commit()
                st.success("Book added successfully!")
            else:
                st.warning("Please enter both book title and author.")

# Search Books
elif menu == "Search Books":
    st.subheader("Search Library Books")

    keyword = st.text_input("Enter book title or author")

    if keyword:
        results = cursor.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ?",
            (f"%{keyword}%", f"%{keyword}%")
        ).fetchall()

        if results:
            for book in results:
                st.write(
                    f"**{book[1]}** by {book[2]} — {book[3]}"
                )
        else:
            st.warning("No matching books found.")

# Issue Book
elif menu == "Issue Book":
    st.subheader("Issue a Book")

    books = cursor.execute(
        "SELECT id, title FROM books WHERE status='Available'"
    ).fetchall()

    students = cursor.execute(
        "SELECT name, roll FROM students ORDER BY name"
    ).fetchall()

    if books and students:
        book_dict = {
            f"{b[1]} (ID: {b[0]})": b[0] for b in books
        }

        student_dict = {
            f"{s[0]} (Roll: {s[1]})": s[0] for s in students
        }

        selected_book = st.selectbox(
            "Select a Book", list(book_dict.keys())
        )

        selected_student = st.selectbox(
            "Select a Student", list(student_dict.keys())
        )

        if st.button("Issue Book"):
            cursor.execute(
                "UPDATE books SET status='Issued', borrower=? WHERE id=?",
                (student_dict[selected_student], book_dict[selected_book])
            )
            conn.commit()
            st.success("Book issued successfully!")

    elif not books:
        st.warning("No available books in the library.")

    elif not students:
        st.warning("Please register a student first.")
# Return Book
elif menu == "Return Book":
    st.subheader("Return a Book")

    books = cursor.execute(
        "SELECT id, title, borrower FROM books WHERE status='Issued'"
    ).fetchall()

    if books:
        book_dict = {
            f"{b[1]} — {b[2]}": b[0] for b in books
        }

        selected = st.selectbox("Select a book", list(book_dict.keys()))

        if st.button("Return Book"):
            cursor.execute(
                "UPDATE books SET status='Available', borrower='' WHERE id=?",
                (book_dict[selected],)
            )
            conn.commit()
            st.success("Book returned successfully!")
    else:
        st.info("No issued books to return.")

# Book Records
elif menu == "Book Records":
    st.subheader("All Library Records")

    records = cursor.execute(
        "SELECT * FROM books ORDER BY id DESC"
    ).fetchall()

    if records:
        for book in records:
            with st.expander(f"{book[1]} — {book[2]}"):
                st.write(f"Book ID: {book[0]}")
                st.write(f"Status: {book[3]}")
                st.write(f"Borrower: {book[4] or 'None'}")
    else:
        st.info("No books have been added yet.")
# Register Student
elif menu == "Register Student":
    st.subheader("Register a Student")

    with st.form("register_student_form"):
        name = st.text_input("Student Name")
        roll = st.text_input("Roll Number")
        department = st.text_input("Department")

        submitted = st.form_submit_button("Register Student")

        if submitted:
            if name.strip() and roll.strip() and department.strip():
                try:
                    cursor.execute(
                        "INSERT INTO students (name, roll, department) VALUES (?, ?, ?)",
                        (name.strip(), roll.strip(), department.strip())
                    )
                    conn.commit()
                    st.success("Student registered successfully!")
                except sqlite3.IntegrityError:
                    st.error("This roll number is already registered.")
            else:
                st.warning("Please fill in all fields.")

# View Students
elif menu == "View Students":
    st.subheader("Registered Students")

    students = cursor.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    if students:
        for student in students:
            st.write(
                f"**{student[1]}** | Roll: {student[2]} | Department: {student[3]}"
            )
    else:
        st.info("No students registered yet.")
conn.close()
