from datetime import datetime

class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author
        # تنسيق الوقت ليكون أوضح
        self.added_time = datetime.now().strftime("%Y-%m-%d %H:%M")

class Library:
    def __init__(self):
        self.books = []

    def add_book(self, book):
        # للتأكد من عدم إضافة نفس الكتاب مرتين
        for existing_book in self.books:
            if existing_book.title == book.title and existing_book.author == book.author:
                return False # الكتاب موجود بالفعل
        self.books.append(book)
        return True

    def remove_book(self, title):
        for book in self.books:
            if book.title == title:
                self.books.remove(book)
                return True # تمت الإزالة بنجاح
        return False # الكتاب غير موجود

    def get_books(self):
        # ترجع قائمة الكتب
        return self.books

# هذا هو السطر الحاسم الذي كان مفقوداً ويتسبب في خطأ الاستيراد!
library = Library()

# إضافة بيانات مبدئية للتجربة (اختياري)
library.add_book(Book("The Alchemist", "Paulo Coelho"))
library.add_book(Book("To Kill a Mockingbird", "Harper Lee"))