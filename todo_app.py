"""To-Do List application (Tkinter GUI). Run: python todo_app.py"""
import json
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk

DATA_FILE = Path(__file__).with_name("tasks.json")
PRIORITIES = ("High", "Medium", "Low")


class TodoApp:
    def __init__(self, root):
        self.root = root
        root.title("To-Do List")
        root.geometry("760x480")
        root.minsize(700, 360)
        self.tasks = self.load()

        self.title = tk.StringVar()
        self.priority = tk.StringVar(value="Medium")
        self.due = tk.StringVar()
        self.search = tk.StringVar()
        self.show = tk.StringVar(value="All")

        self.build_ui()
        self.refresh()

    def build_ui(self):
        form = ttk.Frame(self.root, padding=10)
        form.pack(fill="x")
        ttk.Label(form, text="Task").grid(row=0, column=0, sticky="w")
        ttk.Label(form, text="Priority").grid(row=0, column=1, sticky="w")
        ttk.Label(form, text="Due (YYYY-MM-DD)").grid(row=0, column=2, sticky="w")

        entry = ttk.Entry(form, textvariable=self.title)
        entry.grid(row=1, column=0, sticky="ew", padx=(0, 6))
        entry.bind("<Return>", lambda e: self.add())
        entry.focus()
        ttk.Combobox(form, textvariable=self.priority, values=PRIORITIES,
                     state="readonly", width=9).grid(row=1, column=1, padx=(0, 6))
        ttk.Entry(form, textvariable=self.due, width=18).grid(row=1, column=2, padx=(0, 6))
        ttk.Button(form, text="Add task", command=self.add).grid(row=1, column=3)
        form.columnconfigure(0, weight=1)

        bar = ttk.Frame(self.root, padding=(10, 0))
        bar.pack(fill="x")
        ttk.Label(bar, text="Search").pack(side="left")
        ttk.Entry(bar, textvariable=self.search).pack(side="left", padx=6)
        box = ttk.Combobox(bar, textvariable=self.show, state="readonly", width=12,
                           values=("All", "Pending", "Completed"))
        box.pack(side="left")
        box.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        self.search.trace_add("write", lambda *args: self.refresh())

        buttons = ttk.Frame(self.root, padding=10)
        buttons.pack(side="bottom", fill="x")
        for text, command in (("Mark done / undone", self.toggle),
                              ("Update selected", self.update),
                              ("Delete selected", self.delete)):
            ttk.Button(buttons, text=text, command=command).pack(side="left", padx=(0, 6))
        self.status = ttk.Label(buttons)
        self.status.pack(side="right")

        columns = ("title", "priority", "due", "state")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        for name, heading, width in zip(columns, ("Task", "Priority", "Due", "Status"),
                                        (360, 90, 110, 100)):
            self.tree.heading(name, text=heading)
            self.tree.column(name, width=width)
        self.tree.tag_configure("done", foreground="gray")
        self.tree.tag_configure("overdue", foreground="#c0392b")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(10, 0))
        self.tree.bind("<<TreeviewSelect>>", self.fill_form)
        self.tree.bind("<Double-1>", lambda e: self.toggle())

    def load(self):
        if not DATA_FILE.exists():
            return []
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            backup = DATA_FILE.with_suffix(".bak")
            DATA_FILE.replace(backup)
            messagebox.showwarning("To-Do List", f"Could not read tasks. Old file kept as {backup.name}.")
            return []

    def save(self):
        DATA_FILE.write_text(json.dumps(self.tasks, indent=2), encoding="utf-8")
        self.refresh()

    def read_form(self):
        title, due = self.title.get().strip(), self.due.get().strip()
        if not title:
            messagebox.showerror("To-Do List", "Enter a task name.")
            return None
        if due:
            try:
                due = datetime.strptime(due, "%Y-%m-%d").date().isoformat()
            except ValueError:
                messagebox.showerror("To-Do List", "Use the date format YYYY-MM-DD.")
                return None
        return {"title": title, "priority": self.priority.get(), "due": due}

    def selected(self):
        choice = self.tree.selection()
        if not choice:
            messagebox.showinfo("To-Do List", "Select a task first.")
            return None
        return int(choice[0])

    def fill_form(self, event=None):
        choice = self.tree.selection()
        if choice:
            task = self.tasks[int(choice[0])]
            self.title.set(task["title"])
            self.priority.set(task["priority"])
            self.due.set(task["due"])

    def clear_form(self):
        self.title.set("")
        self.due.set("")
        self.priority.set("Medium")

    def add(self):
        task = self.read_form()
        if task:
            self.tasks.append({**task, "done": False})
            self.clear_form()
            self.save()

    def update(self):
        index = self.selected()
        if index is None:
            return
        task = self.read_form()
        if task:
            self.tasks[index].update(task)
            self.clear_form()
            self.save()

    def toggle(self):
        index = self.selected()
        if index is not None:
            self.tasks[index]["done"] = not self.tasks[index]["done"]
            self.save()

    def delete(self):
        index = self.selected()
        if index is not None and messagebox.askyesno("To-Do List", "Delete this task?"):
            del self.tasks[index]
            self.clear_form()
            self.save()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        query, show = self.search.get().lower(), self.show.get()
        order = sorted(range(len(self.tasks)), key=lambda i: (
            self.tasks[i]["done"], PRIORITIES.index(self.tasks[i]["priority"]),
            self.tasks[i]["due"] or "9999"))
        for i in order:
            task = self.tasks[i]
            if query not in task["title"].lower():
                continue
            if show != "All" and task["done"] != (show == "Completed"):
                continue
            late = not task["done"] and task["due"] and task["due"] < date.today().isoformat()
            tag = "done" if task["done"] else "overdue" if late else ""
            state = "Completed" if task["done"] else "Overdue" if late else "Pending"
            self.tree.insert("", "end", iid=str(i), tags=(tag,),
                             values=(task["title"], task["priority"], task["due"], state))
        done = sum(t["done"] for t in self.tasks)
        self.status.config(text=f"{done} of {len(self.tasks)} completed")


if __name__ == "__main__":
    window = tk.Tk()
    TodoApp(window)
    window.mainloop()