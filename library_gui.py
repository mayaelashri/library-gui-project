import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import csv
from library_classes import Book, Library

library = Library()

root = tk.Tk()
root.title("🎓 Library Management System")
root.geometry("1100x750")
root.configure(bg="#f0f8ff")

# -----------------------------
# Hover Effects
# -----------------------------
def on_enter(e):
    e.widget['background'] = "#555555"
    e.widget['foreground'] = "white"

def on_leave(e, color, fg="white"):
    e.widget['background'] = color
    e.widget['foreground'] = fg


# -----------------------------
# Student Dialog for Borrow 
# -----------------------------
class StudentDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Student Info")
        self.geometry("295x190")
        self.resizable(False, False)
        self.result = None
        self.configure(bg="#f0f8ff")

        tk.Label(self, text="Student Name:", bg="#f0f8ff", font=("Helvetica", 12)).pack(pady=(10, 0))
        self.name_entry = tk.Entry(self, font=("Helvetica", 14), width=20)
        self.name_entry.pack(pady=5)

        tk.Label(self, text="Student ID:", bg="#f0f8ff", font=("Helvetica", 12)).pack(pady=(10, 0))
        self.id_entry = tk.Entry(self, font=("Helvetica", 14), width=20)
        self.id_entry.pack(pady=5)

        btn = tk.Button(self, text="Submit",
                        bg="#0066cc", fg="white",
                        font=("Helvetica", 14, "bold"),
                        width=8, height=1,
                        command=self.submit)
        btn.pack(pady=(15, 10))

        self.name_entry.focus_set()
        self.grab_set()
        self.transient(parent)

    def submit(self):
        name = self.name_entry.get().strip()
        sid = self.id_entry.get().strip()
        if name and sid:
            self.result = (name, sid)
            self.destroy()
        else:
            messagebox.showwarning("Warning", "Fill both fields! ⚠️")


# -----------------------------
# GUI Functions
# -----------------------------
def refresh_books():
    book_list.delete(*book_list.get_children())
    for b in library.books:
        status = "Available ✅" if not b.is_borrowed() else "Borrowed ❌"
        color = "lightgreen" if not b.is_borrowed() else "lightcoral"
        for r in b.get_history():
            if r["late"] and r["returned_on"] is None:
                color = "red"
        book_list.insert("", "end", values=(
            b.get_title(), b.get_author(), b.get_faculty(),
            b.get_department(), b.get_course(),
            b.get_added_time(), status
        ), tags=(color,))

    for tag in ["lightgreen", "lightcoral", "red"]:
        book_list.tag_configure(tag, background=tag)


def add_book():
    title = title_entry.get()
    author = author_entry.get()
    faculty = faculty_entry.get()
    department = dept_entry.get()
    course = course_entry.get()

    if title and author and faculty and department and course:
        library.add_book(Book(title, author, faculty, department, course))
        refresh_books()
        clear_entries()
        messagebox.showinfo("Success", f"Book '{title}' added! ✅")
    else:
        messagebox.showwarning("Warning", "Fill all fields! ⚠️")


def remove_book():
    sel = book_list.selection()
    if sel:
        item = book_list.item(sel[0])
        library.remove_book(item['values'][0])
        refresh_books()
        messagebox.showinfo("Removed", f"Book '{item['values'][0]}' removed 🗑️")
    else:
        messagebox.showwarning("Warning", "Select a book! ⚠️")


def search_book():
    kw = search_entry.get()
    if kw:
        results = library.search_books(kw)
        book_list.delete(*book_list.get_children())
        for b in results:
            status = "Available ✅" if not b.is_borrowed() else "Borrowed ❌"
            color = "lightgreen" if not b.is_borrowed() else "lightcoral"
            for r in b.get_history():
                if r["late"] and r["returned_on"] is None:
                    color = "red"
            book_list.insert("", "end", values=(
                b.get_title(), b.get_author(), b.get_faculty(),
                b.get_department(), b.get_course(),
                b.get_added_time(), status
            ), tags=(color,))
    else:
        refresh_books()


def borrow_book():
    sel = book_list.selection()
    if sel:
        item = book_list.item(sel[0])
        dialog = StudentDialog(root)
        root.wait_window(dialog)
        if dialog.result:
            student_name, student_id = dialog.result
            if library.borrow_book(item['values'][0], student_name, student_id):
                refresh_books()
                messagebox.showinfo("Borrowed", f"{item['values'][0]} borrowed ✅")
            else:
                messagebox.showwarning("Warning", "Already borrowed! ⚠️")
    else:
        messagebox.showwarning("Warning", "Select a book! ⚠️")


def return_book():
    sel = book_list.selection()
    if sel:
        item = book_list.item(sel[0])
        if library.return_book(item['values'][0]):
            refresh_books()
            messagebox.showinfo("Returned", f"{item['values'][0]} returned ✅")
        else:
            messagebox.showwarning("Warning", "Book already available! ⚠️")
    else:
        messagebox.showwarning("Warning", "Select a book! ⚠️")


def view_history():
    sel = book_list.selection()
    if sel:
        item = book_list.item(sel[0])
        for b in library.books:
            if b.get_title() == item['values'][0]:
                history = b.get_history()
                if history:
                    text = "\n".join([
                        f"{i+1}. {r['student_name']} ({r['student_id']}) | "
                        f"Borrowed: {r['borrowed_on']} | Due: {r['due_date']} | "
                        f"Returned: {r['returned_on'] or 'Not yet'} | Late: {'Yes' if r['late'] else 'No'}"
                        for i, r in enumerate(history)
                    ])
                    messagebox.showinfo(f"History: {b.get_title()}", text)
                else:
                    messagebox.showinfo("History", "No borrow history.")
                break
    else:
        messagebox.showwarning("Warning", "Select a book! ⚠️")


# --------------------------------
# NEW FEATURE: Edit Book Details ✏️
# --------------------------------
def edit_book():
    sel = book_list.selection()
    if not sel:
        messagebox.showwarning("Warning", "Select a book to edit! ⚠️")
        return

    item = book_list.item(sel[0])
    old_title = item['values'][0]

    book = None
    for b in library.books:
        if b.get_title() == old_title:
            book = b
            break

    if not book:
        messagebox.showerror("Error", "Book not found!")
        return

    edit_win = tk.Toplevel(root)
    edit_win.title("Edit Book Information")
    edit_win.geometry("350x350")
    edit_win.configure(bg="#f0f8ff")
    edit_win.grab_set()

    fields = [
        ("Title", book.get_title()),
        ("Author", book.get_author()),
        ("Faculty", book.get_faculty()),
        ("Department", book.get_department()),
        ("Course", book.get_course())
    ]

    entries = {}

    for label, value in fields:
        tk.Label(edit_win, text=label, bg="#f0f8ff", font=("Helvetica", 12)).pack(pady=(5, 0))
        e = tk.Entry(edit_win, font=("Helvetica", 13), width=25)
        e.insert(0, value)
        e.pack(pady=2)
        entries[label] = e

    def save_changes():
        new_title = entries["Title"].get().strip()
        new_author = entries["Author"].get().strip()
        new_faculty = entries["Faculty"].get().strip()
        new_department = entries["Department"].get().strip()
        new_course = entries["Course"].get().strip()

        if not all([new_title, new_author, new_faculty, new_department, new_course]):
            messagebox.showwarning("Warning", "Fill all fields! ⚠️")
            return

        book._Book__title = new_title
        book._Book__author = new_author
        book._Book__faculty = new_faculty
        book._Book__department = new_department
        book._Book__course = new_course

        library.save_books()
        refresh_books()
        edit_win.destroy()
        messagebox.showinfo("Updated", "Book information updated successfully ✅")

    tk.Button(edit_win, text="Save",
              bg="#00cc44", fg="white",
              font=("Helvetica", 12),
              width=12, command=save_changes).pack(pady=15)


# -----------------------------
# Sorting
# -----------------------------
def sort_by_date(): library.sort_by_date(); refresh_books()
def sort_by_faculty(): library.sort_by_faculty(); refresh_books()
def sort_by_department(): library.sort_by_department(); refresh_books()
def sort_by_course(): library.sort_by_course(); refresh_books()


def clear_entries():
    for e in [title_entry, author_entry, faculty_entry, dept_entry, course_entry, search_entry]:
        e.delete(0, tk.END)


def export_history_csv():
    filename = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV files", "*.csv")])
    if filename:
        all_hist = []
        for b in library.books:
            for r in b.get_history():
                all_hist.append({
                    "Title": b.get_title(),
                    "Author": b.get_author(),
                    "Faculty": b.get_faculty(),
                    "Department": b.get_department(),
                    "Course": b.get_course(),
                    "Student": r["student_name"],
                    "ID": r["student_id"],
                    "Borrowed": r["borrowed_on"],
                    "Due": r["due_date"],
                    "Returned": r["returned_on"] or "Not yet",
                    "Late": "Yes" if r["late"] else "No"
                })
        if all_hist:
            keys = all_hist[0].keys()
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, keys)
                writer.writeheader()
                writer.writerows(all_hist)
            messagebox.showinfo("Exported", f"CSV saved to {filename} ✅")
        else:
            messagebox.showinfo("No History", "No borrow history to export.")


# -----------------------------
# UI Layout
# -----------------------------
title_label = tk.Label(root, text="🎓 Library Management System",
                       font=("Helvetica", 28, "bold"),
                       bg="#f0f8ff", fg="#cc0000")
title_label.pack(pady=8)

subtitle_label = tk.Label(root, text="Your Online University Library Portal 📚",
                          font=("Helvetica", 16, "italic"),
                          bg="#f0f8ff", fg="#555555")
subtitle_label.pack(pady=2)

# Input Frame
input_frame = tk.Frame(root, bg="#e6f2ff", pady=10)
input_frame.pack(fill="x")

labels = ["Title", "Author", "Faculty", "Department", "Course"]
entries = []

for i, text in enumerate(labels):
    tk.Label(input_frame, text=text, bg="#e6f2ff", font=("Helvetica", 14)).grid(row=0, column=i*2, padx=5, pady=5)
    entry = tk.Entry(input_frame, font=("Helvetica", 14), width=15)
    entry.grid(row=0, column=i*2+1, padx=5, pady=5)
    entries.append(entry)

title_entry, author_entry, faculty_entry, dept_entry, course_entry = entries

# Buttons Frame
buttons_frame = tk.Frame(input_frame, bg="#e6f2ff")
buttons_frame.grid(row=1, column=0, columnspan=10, pady=10)

buttons = [
    ("Add ➕", "#00cc44", add_book),
    ("Remove 🗑️", "#ff3300", remove_book),
    ("Edit ✏️", "#3333cc", edit_book),
    ("Borrow 📖", "#ff9900", borrow_book),
    ("Return 🔄", "#0066cc", return_book),
    ("History 📜", "#996633", view_history),
    ("Export CSV 📤", "#cc6600", export_history_csv)
]

for i, (text, color, func) in enumerate(buttons):
    btn = tk.Button(buttons_frame, text=text, bg=color, fg="white",
                    font=("Helvetica", 12), command=func)
    btn.grid(row=0, column=i, padx=5)
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", lambda e, col=color: on_leave(e, col))

# Search Frame
search_frame = tk.Frame(root, bg="#f0f8ff", pady=10)
search_frame.pack(fill="x")

tk.Label(search_frame, text="Search 🔍", bg="#f0f8ff", font=("Helvetica", 14)).pack(side="left", padx=5)
search_entry = tk.Entry(search_frame, font=("Helvetica", 14))
search_entry.pack(side="left", padx=5)

search_btn = tk.Button(search_frame, text="Search", bg="#0066cc", fg="white",
                       font=("Helvetica", 12), command=search_book)
search_btn.pack(side="left", padx=5)
search_btn.bind("<Enter>", on_enter)
search_btn.bind("<Leave>", lambda e: on_leave(e, "#0066cc"))

clear_btn = tk.Button(search_frame, text="Clear", bg="#999999", fg="white",
                      font=("Helvetica", 12), command=refresh_books)
clear_btn.pack(side="left", padx=5)
clear_btn.bind("<Enter>", on_enter)
clear_btn.bind("<Leave>", lambda e: on_leave(e, "#999999"))

# Sort Frame
sort_frame = tk.Frame(root, bg="#f0f8ff", pady=10)
sort_frame.pack(fill="x")

tk.Label(sort_frame, text="Sort By:", bg="#f0f8ff", font=("Helvetica", 14)).pack(side="left", padx=5)

sort_buttons = [
    ("Date 📅", sort_by_date),
    ("Faculty", sort_by_faculty),
    ("Department", sort_by_department),
    ("Course", sort_by_course)
]

colors = ["#00cc99", "#cc66ff", "#ff9966", "#66ccff"]

for (text, func), color in zip(sort_buttons, colors):
    btn = tk.Button(sort_frame, text=text, bg=color, fg="white",
                    font=("Helvetica", 12), command=func)
    btn.pack(side="left", padx=5)
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", lambda e, col=color: on_leave(e, col))

# Book List Table
columns = ("Title", "Author", "Faculty", "Department", "Course", "Added Time", "Status")

book_frame = tk.Frame(root)
book_frame.pack(fill="both", expand=True, padx=10, pady=10)

scrollbar = tk.Scrollbar(book_frame)
scrollbar.pack(side="right", fill="y")

book_list = ttk.Treeview(book_frame, columns=columns, show="headings",
                         yscrollcommand=scrollbar.set, height=18)

scrollbar.config(command=book_list.yview)

for col in columns:
    book_list.heading(col, text=col)
    book_list.column(col, width=150, anchor="center")

book_list.pack(fill="both", expand=True)

refresh_books()
root.mainloop()
