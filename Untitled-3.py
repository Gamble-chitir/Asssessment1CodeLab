import tkinter as tk
from dataclasses import dataclass, replace
from pathlib import Path
from tkinter import filedialog, font as tkfont, messagebox, ttk

data_file = Path(r"C:/Users/LENOVO/OneDrive/Desktop/LVL5/txt/studentMarks.txt")
if not data_file.is_file():
    data_file = Path(__file__).resolve().parent / "studentMarks.txt"

fields = (
    ("code", "Student number (1000-9999)"),
    ("name", "Student name"),
    ("mark1", "Course mark 1 (0-20)"),
    ("mark2", "Course mark 2 (0-20)"),
    ("mark3", "Course mark 3 (0-20)"),
    ("exam", "Exam mark (0-100)"),
)
limits = {
    "code": (1000, 9999),
    "mark1": (0, 20),
    "mark2": (0, 20),
    "mark3": (0, 20),
    "exam": (0, 100),
}


@dataclass
class Student:
    code: int
    name: str
    mark1: int
    mark2: int
    mark3: int
    exam: int

    @property
    def coursework(self):
        return self.mark1 + self.mark2 + self.mark3

    @property
    def total(self):
        return self.coursework + self.exam

    @property
    def percentage(self):
        return self.total / 160 * 100

    @property
    def grade(self):
        for boundary, letter in ((70, "A"), (60, "B"), (50, "C"), (40, "D")):
            if self.percentage >= boundary:
                return letter
        return "F"

    def to_line(self):
        return ",".join(str(getattr(self, field)) for field, _ in fields)


def parse_field(field, value):
    value = str(value).strip()
    if field == "name":
        if not value:
            raise ValueError("Student name cannot be empty.")
        if "," in value or not value.isprintable():
            raise ValueError("Student name cannot contain commas or control characters.")
        return value

    low, high = limits[field]
    label = dict(fields)[field]
    try:
        number = int(value)
    except ValueError:
        raise ValueError(f"{label}: please enter a whole number.") from None
    if not low <= number <= high:
        raise ValueError(f"{label}: value must be between {low} and {high}.")
    return number


def load_students(path):
    content = Path(path).read_text(encoding="utf-8-sig")
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    if not lines:
        raise ValueError("The file is empty.")
    try:
        declared = int(lines[0])
    except ValueError:
        raise ValueError("The first line must be the number of students.") from None

    students, codes = [], set()
    for number, line in enumerate(lines[1:], start=1):
        parts = line.split(",")
        try:
            if len(parts) != len(fields):
                raise ValueError("expected 6 comma-separated values.")
            student = Student(*(parse_field(f, p) for (f, _), p in zip(fields, parts)))
            if student.code in codes:
                raise ValueError(f"duplicate student number {student.code}.")
        except ValueError as error:
            raise ValueError(f"Student record {number}: {error}") from None
        codes.add(student.code)
        students.append(student)
    return students, declared


def save_students(path, students):
    path = Path(path)
    temp = path.with_name(path.name + ".tmp")
    lines = [str(len(students))] + [s.to_line() for s in students]
    temp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    temp.replace(path)


class Dialog(tk.Toplevel):

    def __init__(self, parent, title):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.configure(background="#E6E6FA")
        self.result = None
        self.body = ttk.Frame(self, padding=15)
        self.body.pack(fill="both", expand=True)
        self.bind("<Escape>", lambda _event: self.destroy())

    def add_buttons(self, row, ok_text, command):
        bar = ttk.Frame(self.body)
        bar.grid(row=row, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(bar, text=ok_text, command=command,
                   style="Accent.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="Cancel", command=self.destroy).pack(side="left")

    def show(self):
        self.wait_visibility()
        self.grab_set()
        self.wait_window()
        return self.result


class SelectStudentDialog(Dialog):

    def __init__(self, parent, students, title):
        super().__init__(parent, title)
        self.students = sorted(students, key=lambda s: s.name.lower())
        self.matches = []

        ttk.Label(self.body, text="Search by name or student number:").grid(
            row=0, column=0, sticky="w")
        self.query = tk.StringVar()
        entry = ttk.Entry(self.body, textvariable=self.query, width=40)
        entry.grid(row=1, column=0, sticky="we", pady=5)
        self.listbox = tk.Listbox(
            self.body, height=10, width=40, exportselection=False,
            font=("Verdana", 10),
            background="#E6E6FA", foreground="#800000",
            selectbackground="#FF6767", selectforeground="white",
            relief="flat", highlightthickness=1,
            highlightbackground="#FF6767", highlightcolor="#FF6767",
            activestyle="none")
        self.listbox.grid(row=2, column=0, sticky="we")
        self.add_buttons(3, "Select", self.choose)

        self.query.trace_add("write", lambda *_: self.refresh())
        self.listbox.bind("<Double-Button-1>", lambda _event: self.choose())
        self.bind("<Return>", lambda _event: self.choose())
        self.refresh()
        entry.focus_set()

    def refresh(self):
        search = self.query.get().strip().lower()
        self.matches = [s for s in self.students
                        if search in s.name.lower() or search in str(s.code)]
        self.listbox.delete(0, "end")
        for s in self.matches:
            self.listbox.insert("end", f"{s.code}  -  {s.name}")
        if self.matches:
            self.listbox.selection_set(0)

    def choose(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showinfo("No student", "No matching student selected.", parent=self)
            return
        self.result = self.matches[selection[0]]
        self.destroy()


class SortDialog(Dialog):
    keys = {
        "Overall percentage": lambda s: s.percentage,
        "Student name": lambda s: s.name.lower(),
        "Student number": lambda s: s.code,
        "Coursework mark": lambda s: s.coursework,
        "Exam mark": lambda s: s.exam,
    }

    def __init__(self, parent):
        super().__init__(parent, "Sort student records")
        ttk.Label(self.body, text="Sort by:").grid(row=0, column=0, sticky="w")
        self.key = tk.StringVar(value="Overall percentage")
        ttk.Combobox(self.body, textvariable=self.key, values=list(self.keys),
                     state="readonly", width=24).grid(row=0, column=1, padx=(10, 0))
        self.descending = tk.BooleanVar(value=False)
        for row, (label, value) in enumerate((("Ascending", False), ("Descending", True)), 1):
            ttk.Radiobutton(self.body, text=label, variable=self.descending,
                            value=value).grid(row=row, column=1, sticky="w", padx=(10, 0))
        self.add_buttons(3, "Sort", self.confirm)

    def confirm(self):
        name = self.key.get()
        self.result = (name, self.keys[name], self.descending.get())
        self.destroy()


class AddStudentDialog(Dialog):

    def __init__(self, parent, existing_codes):
        super().__init__(parent, "Add a student record")
        self.existing_codes = existing_codes
        self.entries = {}
        for row, (field, label) in enumerate(fields):
            ttk.Label(self.body, text=label).grid(row=row, column=0, sticky="w", pady=3)
            entry = ttk.Entry(self.body, width=28)
            entry.grid(row=row, column=1, padx=(10, 0))
            self.entries[field] = entry
        self.add_buttons(len(fields), "Add student", self.confirm)
        self.bind("<Return>", lambda _event: self.confirm())
        self.entries["code"].focus_set()

    def confirm(self):
        values = {}
        for field, entry in self.entries.items():
            try:
                values[field] = parse_field(field, entry.get())
                if field == "code" and values[field] in self.existing_codes:
                    raise ValueError("That student number is already in use.")
            except ValueError as error:
                messagebox.showerror("Invalid input", str(error), parent=self)
                entry.focus_set()
                return
        self.result = Student(**values)
        self.destroy()


class UpdateStudentDialog(Dialog):

    def __init__(self, parent, student, other_codes):
        super().__init__(parent, f"Update {student.name}")
        self.student = student
        self.other_codes = other_codes

        ttk.Label(self.body, text="Which item would you like to update?").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
        self.field = tk.StringVar(value="name")
        for row, (field, label) in enumerate(fields, start=1):
            ttk.Radiobutton(
                self.body, text=f"{label}:  {getattr(student, field)}",
                variable=self.field, value=field, command=self.fill_entry,
            ).grid(row=row, column=0, columnspan=2, sticky="w")

        ttk.Label(self.body, text="New value:").grid(row=7, column=0, sticky="w", pady=(10, 0))
        self.entry = ttk.Entry(self.body, width=28)
        self.entry.grid(row=7, column=1, pady=(10, 0))
        self.add_buttons(8, "Save change", self.confirm)
        self.bind("<Return>", lambda _event: self.confirm())
        self.fill_entry()

    def fill_entry(self):
        self.entry.delete(0, "end")
        self.entry.insert(0, getattr(self.student, self.field.get()))
        self.entry.select_range(0, "end")
        self.entry.focus_set()

    def confirm(self):
        field = self.field.get()
        try:
            value = parse_field(field, self.entry.get())
            if field == "code" and value in self.other_codes:
                raise ValueError("That student number is already in use.")
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=self)
            return
        self.result = replace(self.student, **{field: value})
        self.destroy()


class tab67(tk.Tk):
    columns = (
        ("name", "Student Name", 190),
        ("code", "Number", 90),
        ("coursework", "Coursework /60", 125),
        ("exam", "Exam /100", 95),
        ("percentage", "Overall %", 95),
        ("grade", "Grade", 65),
    )

    def __init__(self, data_file=data_file):
        super().__init__()
        self.title("Student Manager")
        self.geometry("1040x700")
        self.minsize(940, 640)
        self.configure(background="#E6E6FA")
        self.data_file = Path(data_file)
        self.students = []

        self.build_theme()

        self.actions = (
            ("View all student records", self.view_all),
            ("View individual student record", self.view_individual),
            ("Show student with highest total score", self.show_highest),
            ("Show student with lowest total score", self.show_lowest),
            ("Sort student records", self.sort_records),
            ("Add a student record", self.add_student),
            ("Delete a student record", self.delete_student),
            ("Update a student record", self.update_student),
        )
        self.build_menu()
        self.build_widgets()

    def build_menu(self):
        menubar = tk.Menu(self)
        menu = tk.Menu(menubar, tearoff=False)
        for number, (label, command) in enumerate(self.actions, start=1):
            menu.add_command(label=f"{number}. {label}", command=command)
        menu.add_separator()
        menu.add_command(label="Exit", command=self.destroy)
        menubar.add_cascade(label="Menu", menu=menu)
        self.config(menu=menubar)

    def build_theme(self):
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            tkfont.nametofont(name).configure(family="Verdana")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Verdana", 10), background="#E6E6FA", foreground="#800000")
        style.configure("Title.TLabel", font=("Verdana", 18, "bold"))
        style.configure("Heading.TLabel", font=("Verdana", 12, "bold"))
        style.configure("Summary.TLabel", foreground="#800000")

        style.configure("Card.TFrame", background="#E6E6FA", relief="solid", borderwidth=1,
                        bordercolor="#FF6767", lightcolor="#FF6767", darkcolor="#FF6767")
        style.configure("CardTitle.TLabel", background="#E6E6FA", foreground="#800000",
                        font=("Verdana", 9))
        style.configure("CardValue.TLabel", background="#E6E6FA", foreground="#FF6767",
                        font=("Verdana", 20, "bold"))

        style.configure("TButton", padding=(14, 6), background="#FF6767",
                        bordercolor="#FF6767", lightcolor="#FF6767", darkcolor="#FF6767")
        style.map("TButton", background=[("active", "#800000")],
                  foreground=[("active", "white")])
        style.configure("Accent.TButton", background="#FF6767", foreground="white",
                        bordercolor="#FF6767", lightcolor="#FF6767", darkcolor="#FF6767")
        style.map("Accent.TButton", background=[("active", "#800000")])
        style.configure("TEntry", padding=5, fieldbackground="#E6E6FA")
        style.configure("TCombobox", padding=5)
        style.map("TCombobox", fieldbackground=[("readonly", "#E6E6FA")])
        style.configure("TRadiobutton", padding=3)

        style.configure("TScrollbar", background="#FF6767", troughcolor="#E6E6FA",
                        bordercolor="#FF6767", arrowcolor="#800000")
        self.option_add("*TCombobox*Listbox.background", "#E6E6FA")
        self.option_add("*TCombobox*Listbox.foreground", "#800000")
        self.option_add("*TCombobox*Listbox.selectBackground", "#FF6767")

        row_height = tkfont.Font(font=("Verdana", 10)).metrics("linespace") + 14
        style.configure("Treeview", rowheight=row_height, background="#E6E6FA",
                        fieldbackground="#E6E6FA", bordercolor="#FF6767",
                        lightcolor="#FF6767", darkcolor="#FF6767")
        style.map("Treeview", background=[("selected", "#FF6767")],
                  foreground=[("selected", "white")])
        style.configure("Treeview.Heading", font=("Verdana", 10, "bold"), padding=(6, 8),
                        background="#FF6767", relief="flat")
        style.map("Treeview.Heading", background=[("active", "#FF6767")])

    def add_nav_button(self, parent, label, command, row, column):
        button = tk.Button(
            parent, text=label, command=command, font=("Verdana", 9),
            background="#800000", foreground="white", activebackground="#FF6767",
            activeforeground="white", relief="flat", borderwidth=0,
            padx=8, pady=9, cursor="hand2", wraplength=210)
        button.grid(row=row, column=column, sticky="nsew", padx=4, pady=4)
        button.bind("<Enter>", lambda _event: button.config(background="#FF6767"))
        button.bind("<Leave>", lambda _event: button.config(background="#800000"))

    def build_widgets(self):
        main = ttk.Frame(self, padding=20)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="Student Manager", style="Title.TLabel").pack(pady=(0, 10))

        buttons = ttk.Frame(main)
        buttons.pack(fill="x", pady=(0, 14))
        for index, (label, command) in enumerate(self.actions):
            row, column = divmod(index, 4)
            buttons.columnconfigure(column, weight=1, uniform="button")
            self.add_nav_button(buttons, f"{index + 1}. {label}", command, row, column)

        cards = ttk.Frame(main)
        cards.pack(fill="x", padx=4, pady=(0, 14))
        self.stat_values = []
        for column, title in enumerate(("Students in class", "Class average",
                                        "Highest percentage")):
            card_frame = ttk.Frame(cards, style="Card.TFrame", padding=(16, 10))
            card_frame.grid(row=0, column=column, sticky="nsew",
                            padx=(0 if column == 0 else 12, 0))
            cards.columnconfigure(column, weight=1, uniform="card")
            ttk.Label(card_frame, text=title, style="CardTitle.TLabel").pack(anchor="w")
            value = ttk.Label(card_frame, text="-", style="CardValue.TLabel")
            value.pack(anchor="w")
            self.stat_values.append(value)

        self.summary = ttk.Label(main, text="", style="Summary.TLabel", wraplength=640)
        self.summary.pack(side="bottom", anchor="w", pady=(10, 0))

        self.heading = ttk.Label(main, text="", style="Heading.TLabel")
        self.heading.pack(anchor="w", padx=4, pady=(0, 8))

        table_frame = ttk.Frame(main)
        table_frame.pack(fill="both", expand=True)
        self.table = ttk.Treeview(table_frame, show="headings",
                                  columns=[c[0] for c in self.columns])
        for key, title, width in self.columns:
            anchor = "w" if key == "name" else "center"
            self.table.heading(key, text=title, anchor=anchor)
            self.table.column(key, width=width, minwidth=55, anchor=anchor)
        self.table.tag_configure("stripe", background="#E6E6FA")
        self.table.tag_configure("fail", foreground="#800000")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.table.pack(side="left", fill="both", expand=True)

    def load_data(self):
        if not self.data_file.is_file():
            chosen = filedialog.askopenfilename(
                title="Locate studentMarks.txt",
                filetypes=(("Text files", "*.txt"), ("All files", "*.*")))
            if not chosen:
                return False
            self.data_file = Path(chosen)
        try:
            self.students, declared = load_students(self.data_file)
        except (OSError, ValueError) as error:
            messagebox.showerror("Could not load data", str(error))
            return False
        if declared != len(self.students):
            messagebox.showwarning(
                "Check data file",
                f"The first line says {declared} students, but "
                f"{len(self.students)} records were found.")
        self.view_all()
        return True

    def commit(self, new_students):
        try:
            save_students(self.data_file, new_students)
        except OSError as error:
            messagebox.showerror("Could not save", str(error))
            return False
        self.students = new_students
        return True

    def display(self, title, students, summary):
        self.heading.config(text=title)
        self.table.delete(*self.table.get_children())
        for row, s in enumerate(students):
            tags = ["stripe"] if row % 2 else []
            if s.grade == "F":
                tags.append("fail")
            self.table.insert("", "end", tags=tags, values=(
                s.name, s.code, s.coursework, s.exam, f"{s.percentage:.2f}%", s.grade))
        self.summary.config(text=summary)
        self.update_cards()

    def update_cards(self):
        scores = [s.percentage for s in self.students]
        values = (
            len(scores),
            f"{sum(scores) / len(scores):.2f}%" if scores else "N/A",
            f"{max(scores):.2f}%" if scores else "N/A",
        )
        for label, value in zip(self.stat_values, values):
            label.config(text=value)

    def class_summary(self):
        if not self.students:
            return "Number of students: 0    Average percentage: N/A"
        average = sum(s.percentage for s in self.students) / len(self.students)
        return (f"Number of students: {len(self.students)}    "
                f"Average percentage: {average:.2f}%")

    def has_students(self):
        if not self.students:
            messagebox.showinfo("No records", "There are no student records.")
        return bool(self.students)

    def select_student(self, title):
        if not self.has_students():
            return None
        return SelectStudentDialog(self, self.students, title).show()

    def view_all(self):
        self.display("All student records", self.students, self.class_summary())

    def view_individual(self):
        student = self.select_student("View a student record")
        if student:
            self.display("Individual student record", [student], f"Showing {student.name}.")

    def show_highest(self):
        self.show_extreme(max, "Highest")

    def show_lowest(self):
        self.show_extreme(min, "Lowest")

    def show_extreme(self, chooser, word):
        if not self.has_students():
            return
        score = chooser(s.total for s in self.students)
        matches = [s for s in self.students if s.total == score]
        note = f"{word} total score: {score} out of 160."
        if len(matches) > 1:
            note += f" Shared by {len(matches)} students."
        self.display(f"{word} total score", matches, note)

    def sort_records(self):
        if not self.has_students():
            return
        choice = SortDialog(self).show()
        if choice:
            name, key, descending = choice
            order = "descending" if descending else "ascending"
            self.display(f"Sorted by {name.lower()} ({order})",
                         sorted(self.students, key=key, reverse=descending),
                         self.class_summary())

    def add_student(self):
        student = AddStudentDialog(self, {s.code for s in self.students}).show()
        if student and self.commit(self.students + [student]):
            self.view_all()
            messagebox.showinfo("Record added", f"{student.name} has been added.")

    def delete_student(self):
        student = self.select_student("Delete a student record")
        if not student:
            return
        if not messagebox.askyesno(
                "Confirm delete", f"Delete {student.name} ({student.code})?",
                icon="warning", default="no"):
            return
        if self.commit([s for s in self.students if s.code != student.code]):
            self.view_all()
            messagebox.showinfo("Record deleted", f"{student.name} has been deleted.")

    def update_student(self):
        student = self.select_student("Update a student record")
        while student:
            others = {s.code for s in self.students if s.code != student.code}
            updated = UpdateStudentDialog(self, student, others).show()
            if not updated:
                return
            new_list = [updated if s.code == student.code else s for s in self.students]
            if not self.commit(new_list):
                return
            student = updated
            self.display("Updated student record", [student], "Change saved to file.")
            if not messagebox.askyesno(
                    "Saved", f"Change saved. Update another item for {student.name}?"):
                return


def main():
    app = tab67()
    if app.load_data():
        app.mainloop()
    else:
        app.destroy()


if __name__ == "__main__":
    main()