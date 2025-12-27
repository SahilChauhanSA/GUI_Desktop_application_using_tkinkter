import tkinter as tk
from tkinter import messagebox
import mysql.connector
from mysql.connector import Error

# ---------------- Database Setup ----------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="notes_db"
)
cursor = db.cursor()

note_ids = []

# ---------------- Main Window ----------------
root = tk.Tk()
root.title("Smart Desktop App")
root.geometry("620x600")
root.configure(bg="#f4f6f8")
root.resizable(False, False)

# ---------------- Header ----------------
header = tk.Frame(root, bg="#2c3e50", height=60)
header.pack(fill="x")

title_lbl = tk.Label(
    header,
    text="Smart Notes & Calculator",
    fg="white",
    bg="#2c3e50",
    font=("Segoe UI", 18, "bold")
)
title_lbl.pack(pady=12)

# ---------------- Navigation Bar ----------------
nav = tk.Frame(root, bg="#34495e", height=40)
nav.pack(fill="x")

# ---------------- Frame Switch ----------------
def show_notes():
    calc_frame.pack_forget()
    notes_frame.pack(fill="both", expand=True)

def show_calculator():
    notes_frame.pack_forget()
    calc_frame.pack(fill="both", expand=True)

tk.Button(nav, text="Notes", command=show_notes,
        bg="#1abc9c", fg="white", width=15).pack(side="left", padx=10, pady=5)

tk.Button(nav, text="Calculator", command=show_calculator,
        bg="#3498db", fg="white", width=15).pack(side="left", padx=10, pady=5)

# ---------------- Notes Logic ----------------
def load_notes():
    listbox.delete(0, tk.END)
    note_ids.clear()
    try:
        cursor.execute("SELECT id, title FROM notes")
        for note in cursor.fetchall():
            listbox.insert(tk.END, note[1][:50])
            note_ids.append(note[0])
    except Error as e:
        messagebox.showerror("Database Error", str(e))

def add_note():
    title = title_entry.get().strip()
    content = text_area.get("1.0", tk.END).strip()

    if not title or not content:
        messagebox.showerror("Validation Error", "Title and content required")
        return

    cursor.execute(
        "INSERT INTO notes (title, content) VALUES (%s, %s)",
        (title, content)
    )
    db.commit()
    title_entry.delete(0, tk.END)
    text_area.delete("1.0", tk.END)
    load_notes()

def view_note():
    if not listbox.curselection():
        messagebox.showwarning("Selection", "Select a note")
        return

    index = listbox.curselection()[0]
    note_id = note_ids[index]

    cursor.execute("SELECT title, content FROM notes WHERE id=%s", (note_id,))
    note = cursor.fetchone()

    title_entry.delete(0, tk.END)
    text_area.delete("1.0", tk.END)
    title_entry.insert(0, note[0])
    text_area.insert(tk.END, note[1])

def delete_note():
    if not listbox.curselection():
        messagebox.showwarning("Selection", "Select a note")
        return

    if not messagebox.askyesno("Confirm", "Delete this note?"):
        return

    index = listbox.curselection()[0]
    note_id = note_ids[index]
    cursor.execute("DELETE FROM notes WHERE id=%s", (note_id,))
    db.commit()
    load_notes()
    title_entry.delete(0, tk.END)
    text_area.delete("1.0", tk.END)

# ---------------- Notes Frame ----------------
notes_frame = tk.Frame(root, bg="#f4f6f8")

tk.Label(notes_frame, text="📝 Notes Manager",
        font=("Segoe UI", 16, "bold"),
        bg="#f4f6f8").pack(pady=10)

form = tk.Frame(notes_frame, bg="#f4f6f8")
form.pack(pady=5)

tk.Label(form, text="Title", bg="#f4f6f8").grid(row=0, column=0, sticky="w")
title_entry = tk.Entry(form, width=45)
title_entry.grid(row=1, column=0, pady=5)

tk.Label(form, text="Content", bg="#f4f6f8").grid(row=2, column=0, sticky="w")
text_area = tk.Text(form, width=60, height=8)
text_area.grid(row=3, column=0, pady=5)

btns = tk.Frame(notes_frame, bg="#f4f6f8")
btns.pack(pady=5)

tk.Button(btns, text="Add", width=12, bg="#27ae60", fg="white", command=add_note).grid(row=0, column=0, padx=5)
tk.Button(btns, text="View", width=12, bg="#2980b9", fg="white", command=view_note).grid(row=0, column=1, padx=5)
tk.Button(btns, text="Delete", width=12, bg="#c0392b", fg="white", command=delete_note).grid(row=0, column=2, padx=5)

tk.Label(notes_frame, text="Saved Notes", bg="#f4f6f8",
        font=("Segoe UI", 12, "bold")).pack(pady=5)

listbox = tk.Listbox(notes_frame, width=75, height=8)
listbox.pack(pady=5)

# ---------------- Calculator Frame ----------------
calc_frame = tk.Frame(root, bg="#f4f6f8")
expression = tk.StringVar()

def press(key):
    expression.set(expression.get() + key)

def calculate():
    try:
        expression.set(str(eval(expression.get())))
    except:
        expression.set("Error")

def clear():
    expression.set("")

tk.Label(calc_frame, text=" Calculator",
        font=("Segoe UI", 16, "bold"),
        bg="#f4f6f8").pack(pady=10)

tk.Entry(calc_frame, textvariable=expression, font=("Segoe UI", 18),
        justify="right", width=20).pack(pady=10)

buttons = [
    ('7','8','9','/'),
    ('4','5','6','*'),
    ('1','2','3','-'),
    ('0','.','=','+')
]

for row in buttons:
    r = tk.Frame(calc_frame, bg="#f4f6f8")
    r.pack()
    for char in row:
        if char == '=':
            tk.Button(r, text=char, width=6, bg="#27ae60",
                    fg="white", command=calculate).pack(side="left", padx=2, pady=2)
        else:
            tk.Button(r, text=char, width=6,
                    command=lambda c=char: press(c)).pack(side="left", padx=2, pady=2)

tk.Button(calc_frame, text="Clear", width=26, bg="#e67e22",
        fg="white", command=clear).pack(pady=10)

# ---------------- Start App ----------------
load_notes()
notes_frame.pack(fill="both", expand=True)
root.mainloop()
