import tkinter as tk
from tkinter import messagebox, ttk
import csv
import os

class LibrarySystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("900x550")
        self.root.configure(bg="#f0f0f0") #bgcolor

        self.file = "books.csv"
        self.columns = ("ID", "Title", "Author", "Status", "Borrower")

        # head title Label
        title = tk.Label(self.root, text="      Library Management System",
                         font=("Helvetica", 20, "bold"), bg="#f0f0f0")
        title.pack(pady=10)

        # L frame 4 buttons
        self.left_frame = tk.Frame(self.root, bg="#f0f0f0")
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # R frame 4 table and search
        self.right_frame = tk.Frame(self.root, bg="#f0f0f0")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Search bar
        self.create_search_bar()

        # Status bar
        self.status_bar = tk.Label(self.root, text="Select a book", bd=1, relief=tk.SUNKEN, anchor="w")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Init. table and btns
        self.create_table()
        self.create_buttons()
        self.create_file_if_not_exists()
        self.load_data()

    # pre loaded books ( csv file )
    def create_file_if_not_exists(self):
        if not os.path.exists(self.file):
            with open(self.file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(self.columns)
                default_books = [
                    [1, "The Hobbit", "Tolkien", "Available", ""],
                    [2, "1984", "George Orwell", "Available", ""],
                    [3, "To Kill a Mockingbird", "Harper Lee", "Borrowed", "Sahiru"],
                    [4, "The Alchemist", "Paulo Coelho", "Available", ""],
                    [5, "The Da Vinci Code", "Dan Brown", "Available", ""],
                    [6, "Harry Potter", "J.K. Rowling", "Available", ""],
                    [7, "Sherlock Holmes", "Arthur Conan Doyle", "Available", ""],
                    [8, "Pride and Prejudice", "Jane Austen", "Available", ""],
                    [9, "The Silent Patient", "Alex Michaelides", "Borrowed", "Janindu"],
                    [10, "Breathless", "P.B.Vimukthi", "Available", ""]
                ]
                writer.writerows(default_books)

    # search bar edit
    def create_search_bar(self):
        search_frame = tk.Frame(self.right_frame, bg="#f0f0f0")
        search_frame.pack(fill=tk.X, pady=5)
        tk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Helvetica", 12))
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.search_entry.bind("<KeyRelease>", self.search_books)

    def search_books(self, event):
        query = self.search_entry.get().lower()
        self.tree.delete(*self.tree.get_children())
        with open(self.file, newline="") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if query in row[1].lower() or query in row[2].lower():
                    tag = "borrowed" if row[3] == "Borrowed" else "available"
                    self.tree.insert("", tk.END, values=row, tags=(tag,))

    # table
    def create_table(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=("Helvetica", 12, "bold"),
                        foreground="#333333", background="#D3D3D3")
        style.configure("Treeview", font=("Helvetica", 11), rowheight=25)
        style.map("Treeview", background=[("selected", "#8A8AFF")])

        self.tree = ttk.Treeview(self.right_frame, columns=self.columns, show="headings")
        for col in self.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")

        scrollbar = ttk.Scrollbar(self.right_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.tag_configure("borrowed", background="#FFCCCC")
        self.tree.tag_configure("available", background="#CCFFCC")
        self.tree.bind("<<TreeviewSelect>>", self.update_status_bar)

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        with open(self.file, newline="") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                tag = "borrowed" if row[3] == "Borrowed" else "available"
                self.tree.insert("", tk.END, values=row, tags=(tag,))

    # status bar
    def update_status_bar(self, event=None):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0], "values")
            self.status_bar.config(text=f"Selected: {values[1]} by {values[2]} – Status: {values[3]}")
        else:
            self.status_bar.config(text="Select a book")

    # side buttons
    def create_buttons(self):
        buttons = [
            ("Borrow", "#8A8AFF", "black", self.borrow_book),
            ("Return", "#92FF8A", "black", self.return_book),
            ("Add", "#F7F990", "black", self.add_book),
            ("Remove", "#F2A697", "black", self.remove_book)
        ]
        for text, bg, fg, cmd in buttons:
            btn_frame = tk.Frame(self.left_frame, bg="#f0f0f0")
            btn_frame.pack(pady=10)
            btn = tk.Label(btn_frame, text=text, bg=bg, fg=fg,
                           font=("Helvetica", 12, "bold"), width=12, height=2, bd=0, relief="ridge")
            btn.pack(pady=10)
            btn.bind("<Button-1>", lambda e, c=cmd: c())
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="gray"))
            btn.bind("<Leave>", lambda e, b=btn, c=bg: b.config(bg=c))

    # book selection
    def get_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a book first")
            return None
        return self.tree.item(selected[0])["values"]

    # borrow book
    def borrow_book(self):
        book = self.get_selected()
        if not book:
            return
        if book[3] == "Borrowed":
            messagebox.showinfo("Info", "Book already borrowed")
            return

        top = tk.Toplevel(self.root)
        top.title("Borrow Book")
        tk.Label(top, text=f"Borrow: {book[1]}", font=("Helvetica", 12)).pack(pady=5)
        tk.Label(top, text="Enter borrower name", font=("Helvetica", 12)).pack(pady=5)

        name_entry = tk.Entry(top, width=30, font=("Helvetica", 12))
        name_entry.pack(pady=5)
        name_entry.focus()

        def confirm(event=None):
            name = name_entry.get().strip()
            if not name:
                messagebox.showwarning("Warning", "Name required")
                return
            self.update_book(book[0], "Borrowed", name)
            top.destroy()

        tk.Button(top, text="Confirm", command=confirm).pack(pady=10)
        top.bind("<Return>", confirm)

    # returning books
    def return_book(self):
        book = self.get_selected()
        if not book:
            return
        if book[3] == "Available":
            messagebox.showinfo("Info", "Book already in library")
            return
        self.update_book(book[0], "Available", "")

    # add book
    def add_book(self):
        top = tk.Toplevel(self.root)
        top.title("Add Book")
        tk.Label(top, text="Title", font=("Helvetica", 12)).grid(row=0, column=0, pady=5)
        title_entry = tk.Entry(top, width=30, font=("Helvetica", 12))
        title_entry.grid(row=0, column=1, padx=5, pady=5)
        title_entry.focus()

        tk.Label(top, text="Author", font=("Helvetica", 12)).grid(row=1, column=0, pady=5)
        author_entry = tk.Entry(top, width=30, font=("Helvetica", 12))
        author_entry.grid(row=1, column=1, padx=5, pady=5)

        def save(event=None):
            title = title_entry.get().strip()
            author = author_entry.get().strip()
            if not title or not author:
                messagebox.showwarning("Warning", "Fill all fields")
                return
            with open(self.file, "r") as f:
                rows = list(csv.reader(f))
                new_id = int(rows[-1][0]) + 1 if len(rows) > 1 else 1
            with open(self.file, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([new_id, title, author, "Available", ""])
            self.load_data()
            top.destroy()

        tk.Button(top, text="Save", command=save).grid(row=2, columnspan=2, pady=10)
        top.bind("<Return>", save)

    # remove book
    def remove_book(self):
        book = self.get_selected()
        if not book:
            return
        if not messagebox.askyesno("Confirm", "Delete this book?"):
            return
        with open(self.file, "r") as f:
            rows = list(csv.reader(f))
        with open(self.file, "w", newline="") as f:
            writer = csv.writer(f)
            for row in rows:
                if row[0] != str(book[0]):
                    writer.writerow(row)
        self.load_data()

    # update book
    def update_book(self, book_id, status, borrower):
        with open(self.file, "r") as f:
            rows = list(csv.reader(f))
        for row in rows:
            if row[0] == str(book_id):
                row[3] = status
                row[4] = borrower
        with open(self.file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(rows)
        self.load_data()


# to run
if __name__ == "__main__":
    root = tk.Tk()
    app = LibrarySystem(root)
    root.mainloop()