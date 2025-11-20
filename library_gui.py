import tkinter as tk
from tkinter import messagebox, simpledialog

# الاستيراد أصبح يعمل الآن بعد تعديل ملف library_classes.py
from library_classes import Book, library

def refresh_listbox():
    """تحديث قائمة الكتب في Listbox."""
    book_listbox.delete(0, tk.END)
    # استخدام الكائن library الذي تم استيراده
    for book in library.get_books():
        # عرض اسم الكتاب والمؤلف
        book_listbox.insert(tk.END, f"{book.title} by {book.author}")

# =========================================================
#  تعريف الدوال
# =========================================================

def add_book_gui():
    """فتح مربع حوار لإضافة كتاب جديد."""
    title = simpledialog.askstring("إضافة كتاب", "أدخل عنوان الكتاب:")
    if title:
        author = simpledialog.askstring("إضافة كتاب", f"أدخل اسم مؤلف {title}:")
        if author:
            new_book = Book(title, author)
            if library.add_book(new_book):
                messagebox.showinfo("نجاح", "تمت إضافة الكتاب بنجاح.")
                refresh_listbox()
            else:
                messagebox.showwarning("تحذير", "الكتاب موجود بالفعل في المكتبة.")

def remove_book_gui():
    """فتح مربع حوار لحذف كتاب."""
    title = simpledialog.askstring("حذف كتاب", "أدخل عنوان الكتاب المراد حذفه:")
    if title:
        if library.remove_book(title):
            messagebox.showinfo("نجاح", "تم حذف الكتاب بنجاح.")
            refresh_listbox()
        else:
            messagebox.showerror("خطأ", "الكتاب غير موجود بعنوان '{}'".format(title))

# =========================================================
#  إنشاء الواجهة الرسومية
# =========================================================

# نافذة Tkinter الرئيسية
root = tk.Tk()
root.title("نظام إدارة المكتبة")
root.geometry("400x380")
# لغة الواجهة إلى العربية
root.option_add('*Font', 'Arial 10')

# ====================
#  قائمة الكتب (Listbox)
# ====================
book_listbox = tk.Listbox(root, width=50)
book_listbox.pack(padx=20, pady=20)

# ====================
#  الأزرار
# ====================

add_button = tk.Button(root, text="إضافة كتاب", command=add_book_gui)
add_button.pack(pady=5)

remove_button = tk.Button(root, text="حذف كتاب", command=remove_book_gui)
remove_button.pack(pady=5)

# ====================
#  التشغيل
# ====================

# تحديث القائمة عند بدء التشغيل لأول مرة
refresh_listbox()

root.mainloop()