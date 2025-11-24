import json
from datetime import datetime, timedelta

# -----------------------------
# Base Class: Book (Encapsulation)
# -----------------------------
class Book:
    def __init__(self, title, author, faculty, department, course, added_time=None, borrowed=False, history=None):
        self.__title = title           
        self.__author = author         
        self.__faculty = faculty       # Faculty replaces genre
        self.__department = department 
        self.__course = course         
        self.__added_time = added_time if added_time else datetime.now().strftime("%Y-%m-%d %H:%M")
        self.__borrowed = borrowed     
        self.__history = history if history else []

    # Encapsulation: Getters
    def get_title(self): return self.__title
    def get_author(self): return self.__author
    def get_faculty(self): return self.__faculty
    def get_department(self): return self.__department
    def get_course(self): return self.__course
    def get_added_time(self): return self.__added_time
    def is_borrowed(self): return self.__borrowed
    def get_history(self): return self.__history

    # Borrow / Return
    def borrow(self, student_name, student_id, days_due=14):
        self.__borrowed = True
        due_date = (datetime.now() + timedelta(days=days_due)).strftime("%Y-%m-%d")
        self.__history.append({
            "student_name": student_name,
            "student_id": student_id,
            "borrowed_on": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "due_date": due_date,
            "returned_on": None,
            "late": False
        })

    def return_book(self):
        self.__borrowed = False
        for record in reversed(self.__history):
            if record["returned_on"] is None:
                record["returned_on"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                due = datetime.strptime(record["due_date"], "%Y-%m-%d")
                returned = datetime.now()
                if returned.date() > due.date():
                    record["late"] = True
                break

    # Polymorphism: display info
    def display_info(self):
        status = "Borrowed ❌" if self.__borrowed else "Available ✅"
        return (f"{self.__title} by {self.__author} | Faculty: {self.__faculty} | "
                f"Dept: {self.__department} | Course: {self.__course} | Added: {self.__added_time} | {status}")

# -----------------------------
# Inheritance: Library Class
# -----------------------------
class Library:
    def __init__(self, filename="university_library.json"):
        self.filename = filename
        self.books = []
        self.load_books()

    # CRUD
    def add_book(self, book: Book):
        self.books.append(book)
        self.save_books()

    def remove_book(self, title):
        self.books = [b for b in self.books if b.get_title() != title]
        self.save_books()

    def search_books(self, keyword):
        return [b for b in self.books if keyword.lower() in b.get_title().lower()
                or keyword.lower() in b.get_author().lower()
                or keyword.lower() in b.get_department().lower()
                or keyword.lower() in b.get_course().lower()]

    # Borrow / Return
    def borrow_book(self, title, student_name, student_id):
        for book in self.books:
            if book.get_title() == title and not book.is_borrowed():
                book.borrow(student_name, student_id)
                self.save_books()
                return True
        return False

    def return_book(self, title):
        for book in self.books:
            if book.get_title() == title and book.is_borrowed():
                book.return_book()
                self.save_books()
                return True
        return False

    # Sorting
    def sort_by_date(self): self.books.sort(key=lambda x: x.get_added_time())
    def sort_by_faculty(self): self.books.sort(key=lambda x: x.get_faculty().lower())
    def sort_by_department(self): self.books.sort(key=lambda x: x.get_department().lower())
    def sort_by_course(self): self.books.sort(key=lambda x: x.get_course().lower())

    # Save / Load JSON
    def save_books(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump([{
                "title": b.get_title(),
                "author": b.get_author(),
                "faculty": b.get_faculty(),
                "department": b.get_department(),
                "course": b.get_course(),
                "added_time": b.get_added_time(),
                "borrowed": b.is_borrowed(),
                "history": b.get_history()
            } for b in self.books], f, indent=4, ensure_ascii=False)

    def load_books(self):
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    # Fallback: support old 'genre' key
                    faculty = item.get('faculty') or item.get('genre', 'General')
                    self.books.append(Book(
                        item['title'],
                        item['author'],
                        faculty,
                        item.get('department', 'General'),
                        item.get('course', 'General'),
                        item.get('added_time'),
                        item.get('borrowed', False),
                        item.get('history', [])
                    ))
        except FileNotFoundError:
            self.books = []