# finance_manager.py

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from tkcalendar import Calendar
import json
import os
import matplotlib.pyplot as plt


# Expense Class to represent individual expenses
class Expense:
    def __init__(self, description, amount, category, date):
        self.description = description
        self.amount = float(amount)
        self.category = category
        self.date = date

    def __repr__(self):
        return f"{self.date} | {self.description}: ${self.amount:.2f} [{self.category}]"


class FinanceManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance Manager")
        self.root.geometry("1400x900")
        self.root.minsize(760, 600)
        self.root.resizable(True, True)
        self.root.configure(bg="#dcecff")

        self.expenses = []
        self.budget = 1500.00
        self.editing_expense_index = None
        self.load_data()

        # Set up main window layout
        self.setup_styles()
        self.setup_ui()
        self.display_all_expenses()
        self.update_totals()

    def setup_styles(self):
        # ttk styling keeps the colorful buttons consistent across systems
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Finance.Treeview",
            background="#ffffff",
            foreground="#142d55",
            fieldbackground="#ffffff",
            rowheight=34,
            font=("Arial", 10),
            borderwidth=0
        )
        style.configure(
            "Finance.Treeview.Heading",
            background="#174f8c",
            foreground="white",
            font=("Arial", 12, "bold"),
            relief="flat",
            padding=7
        )
        style.map(
            "Finance.Treeview",
            background=[("selected", "#c9e4ff")],
            foreground=[("selected", "#142d55")]
        )

        style.configure(
            "Finance.TCombobox",
            fieldbackground="white",
            background="white",
            foreground="#142d55",
            font=("Arial", 11)
        )

        for name, color, active in [
            ("Add.TButton", "#16a34a", "#12813b"),
            ("Delete.TButton", "#ef4444", "#c92f2f"),
            ("Summary.TButton", "#1682e8", "#0e63b7"),
            ("Visualize.TButton", "#7040d8", "#5630ad"),
            ("Budget.TButton", "#e59a16", "#c17d0b"),
        ]:
            style.configure(
                name,
                background=color,
                foreground="white",
                font=("Arial", 12, "bold"),
                borderwidth=0,
                padding=(18, 12),
                relief="flat"
            )
            style.map(
                name,
                background=[("active", active), ("pressed", active)],
                foreground=[("active", "white"), ("pressed", "white")]
            )

    def setup_ui(self):
        # ------------------------------------------------------------
        # Decorative background inspired by the supplied design
        # ------------------------------------------------------------
        self.bg_canvas = tk.Canvas(
            self.root,
            bg="#dcecff",
            highlightthickness=0
        )
        self.bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.draw_background()

        # ------------------------------------------------------------
        # Main container
        # ------------------------------------------------------------
        main = tk.Frame(self.root, bg="#dcecff")
        main.place(relx=0, rely=0, relwidth=1, relheight=1)

        # ------------------------------------------------------------
        # Header
        # ------------------------------------------------------------
        header = tk.Frame(main, bg="#174f8c", height=78)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Personal Finance Manager",
            bg="#174f8c",
            fg="white",
            font=("Arial", 24, "bold")
        ).pack(pady=17)

        tk.Label(
            header,
            text="Track Today  •  Build a Brighter Tomorrow  ▥",
            bg="#174f8c",
            fg="#d9ecff",
            font=("Arial", 10, "italic")
        ).place(relx=0.975, y=28, anchor="e")

        # ------------------------------------------------------------
        # Content
        # ------------------------------------------------------------
        content = tk.Frame(main, bg="#dcecff")
        content.pack(fill="both", expand=True, padx=32, pady=24)

        # ------------------------------------------------------------
        # Top entry card
        # ------------------------------------------------------------
        entry_card = tk.Frame(
            content,
            bg="#f8fbff",
            highlightbackground="#c4dcf4",
            highlightthickness=1
        )
        entry_card.pack(fill="x", pady=(0, 18))
        entry_card.configure(height=245)
        entry_card.pack_propagate(False)

        # Finance icon / message
        intro = tk.Frame(entry_card, bg="#f8fbff", width=210)
        intro.pack(side="left", fill="y", padx=(20, 5))
        intro.pack_propagate(False)

        tk.Label(
            intro, text="💰",
            bg="#f8fbff",
            font=("Arial", 40)
        ).pack(pady=(16, 0))

        tk.Label(
            intro, text="Manage Expenses",
            bg="#f8fbff", fg="#17345f",
            font=("Arial", 14, "bold")
        ).pack()

        tk.Label(
            intro, text="Reach Your Goals",
            bg="#f8fbff", fg="#3d628c",
            font=("Arial", 11)
        ).pack(pady=2)

        # Form
        form = tk.Frame(entry_card, bg="#f8fbff")
        form.pack(side="left", fill="both", expand=True, padx=8, pady=10)

        label_font = ("Arial", 11, "bold")

        tk.Label(
            form, text="Description:", bg="#f8fbff",
            fg="#17345f", font=label_font
        ).grid(row=0, column=0, sticky="e", padx=(0, 12), pady=7)

        self.description_entry = tk.Entry(
            form, bg="white", fg="#17345f",
            relief="solid", bd=1, font=("Arial", 11)
        )
        self.description_entry.grid(
            row=0, column=1, sticky="ew", pady=7, ipady=8
        )

        tk.Label(
            form, text="Amount:", bg="#f8fbff",
            fg="#17345f", font=label_font
        ).grid(row=1, column=0, sticky="e", padx=(0, 12), pady=7)

        self.amount_entry = tk.Entry(
            form, bg="white", fg="#17345f",
            relief="solid", bd=1, font=("Arial", 11)
        )
        self.amount_entry.grid(
            row=1, column=1, sticky="ew", pady=7, ipady=8
        )

        tk.Label(
            form, text="Category:", bg="#f8fbff",
            fg="#17345f", font=label_font
        ).grid(row=2, column=0, sticky="e", padx=(0, 12), pady=7)

        self.category_combobox = ttk.Combobox(
            form,
            values=["Food", "Rent", "Utilities", "Entertainment", "Other"],
            style="Finance.TCombobox",
            state="readonly"
        )
        self.category_combobox.grid(
            row=2, column=1, sticky="ew", pady=7, ipady=6
        )
        self.category_combobox.set("Food")
        form.columnconfigure(1, weight=1)

        tk.Label(
            form, text="Date:",
            bg="#f8fbff",
            fg="#17345f",
            font=label_font).grid(row=3, column=0, sticky="e", padx=(0, 12), pady=7)
        # Date field with a dropdown arrow, matching the supplied screenshot.
        # A separate Calendar popup is used for reliable date selection.
        date_picker_frame = tk.Frame(form, bg="#f8fbff")
        date_picker_frame.grid(
            row=3, column=1, sticky="ew", pady=7
        )
        date_picker_frame.columnconfigure(0, weight=1)

        self.date_entry = tk.Entry(
            date_picker_frame,
            bg="white",
            fg="#17345f",
            relief="solid",
            bd=1,
            font=("Arial", 11)
        )
        self.date_entry.grid(
            row=0, column=0, sticky="ew", ipady=5
        )
        self.date_entry.insert(
            0, datetime.today().strftime("%Y-%m-%d")
        )

        self.calendar_dropdown_button = ttk.Button(
            date_picker_frame,
            text="▼",
            width=3,
            command=self.open_calendar_popup
        )
        self.calendar_dropdown_button.grid(
            row=0, column=1, sticky="ns"
        )

        # Add button
        add_area = tk.Frame(entry_card, bg="#f8fbff", width=250)
        add_area.pack(side="right", fill="y", padx=(18, 25))
        add_area.pack_propagate(False)

        self.add_button = ttk.Button(
            add_area,
            text="＋  Add Expense",
            command=self.add_expense,
            style="Add.TButton"
        )
        self.add_button.pack(fill="x", pady=(20, 10))

        self.cancel_edit_button = ttk.Button(
            add_area,
            text="Cancel Edit",
            command=self.cancel_edit
        )

        # Monthly Budget moved from the bottom summary cards
        # into the expense entry section.
        budget_card = tk.Frame(
            add_area, bg="#fff2d6",
            highlightbackground="#f3c96b",
            highlightthickness=1,
            height=100
        )
        budget_card.pack(fill="x", pady=(0, 8))
        budget_card.pack_propagate(False)

        tk.Label(
            budget_card, text="Monthly Budget",
            bg="#fff2d6", fg="#684c13",
            font=("Arial", 11, "bold")
        ).pack(pady=(8, 3))

        budget_row = tk.Frame(budget_card, bg="#fff2d6")
        budget_row.pack()

        self.budget_entry = tk.Entry(
            budget_row, width=12,
            bg="white", fg="#684c13",
            relief="solid", bd=1,
            justify="center",
            font=("Arial", 14, "bold")
        )
        self.budget_entry.insert(0, f"{self.budget:.2f}")
        self.budget_entry.pack(side="left", padx=5, ipady=2)

        ttk.Button(
            budget_row, text="Update",
            command=self.update_totals,
            style="Budget.TButton"
        ).pack(side="left", padx=5)

        # ------------------------------------------------------------
        # Expense table
        # ------------------------------------------------------------
        table_card = tk.Frame(
            content,
            bg="#ffffff",
            highlightbackground="#b9d5f2",
            highlightthickness=1,
            height=300
        )
        table_card.pack(fill="both", expand=True, pady=(0, 10))
        table_card.pack_propagate(False)

        table_header = tk.Frame(table_card, bg="#174f8c", height=50)
        table_header.pack(fill="x")
        table_header.pack_propagate(False)

        tk.Label(
            table_header, text="Your Expenses",
            bg="#174f8c", fg="white",
            font=("Arial", 13, "bold")
        ).pack(side="left", padx=18, pady=14)

        # ------------------------------------------------------------
        # Search and Filter Controls
        # ------------------------------------------------------------
        filter_area = tk.Frame(table_card, bg="white")
        filter_area.pack(fill="x", padx=12, pady=10)

        # Search by expense description
        tk.Label(
            filter_area,
            text="Search:",
            bg="white",
            fg="#17345f",
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=(5, 8))

        self.search_entry = tk.Entry(
            filter_area,
            width=20,
            font=("Arial", 10)
        )
        self.search_entry.pack(side="left", padx=5, ipady=3)

        ttk.Button(
            filter_area,
            text="Search",
            command=self.filter_expenses
        ).pack(side="left", padx=5)

        # Filter by expense category
        tk.Label(
            filter_area,
            text="Category:",
            bg="white",
            fg="#17345f",
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=(15, 5))

        self.filter_category_combobox = ttk.Combobox(
            filter_area,
            values=[
                "All Categories",
                "Food",
                "Rent",
                "Utilities",
                "Entertainment",
                "Other"
            ],
            state="readonly",
            width=18
        )
        self.filter_category_combobox.pack(side="left", padx=5)
        self.filter_category_combobox.set("All Categories")

        ttk.Button(
            filter_area,
            text="Clear Filters",
            command=self.clear_filters
        ).pack(side="left", padx=5)

        # ------------------------------------------------------------
        # Expense TreeView
        # ------------------------------------------------------------
        table_area = tk.Frame(table_card, bg="white")
        table_area.pack(fill="both", expand=True, padx=8, pady=8)

        self.tree = ttk.Treeview(
            table_area,
            columns=("Date", "Description", "Amount", "Category", "Budget"),
            show="headings",
            style="Finance.Treeview",
            selectmode="browse"
        )

        self.tree.heading("Description", text="Description")
        self.tree.heading("Amount", text="Amount")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Budget", text="Budget After Expense")
        self.tree.heading("Date", text="Date")

        self.tree.column("Description", anchor="w", width=260, minwidth=110, stretch=True)
        self.tree.column("Amount", anchor="center", width=120, minwidth=75, stretch=True)
        self.tree.column("Category", anchor="center", width=150, minwidth=90, stretch=True)
        self.tree.column("Budget", anchor="center", width=190, minwidth=120, stretch=True)
        self.tree.column("Date", anchor="center", width=115, minwidth=90, stretch=True)

        self.tree.tag_configure("even", background="#ffffff")
        self.tree.tag_configure("odd", background="#edf6ff")

        self.tree.pack(fill="both", expand=True)

        # ------------------------------------------------------------
        # Action buttons
        # ------------------------------------------------------------
        actions = tk.Frame(content, bg="#dcecff")
        actions.pack(fill="x", pady=(0, 10))

        ttk.Button(
            actions, text="Edit Selected",
            command=self.edit_expense
        ).pack(side="left", fill="x", expand=True, padx=5, ipady=3)

        ttk.Button(
            actions, text="Delete Selected",
            command=self.delete_expense,
            style="Delete.TButton"
        ).pack(side="left", fill="x", expand=True, padx=5, ipady=3)

        ttk.Button(
            actions, text="◔  Show Summary",
            command=self.show_summary,
            style="Summary.TButton"
        ).pack(side="left", fill="x", expand=True, padx=5, ipady=3)

        ttk.Button(
            actions, text="▥  Visualize Spending",
            command=self.visualize_spending,
            style="Visualize.TButton"
        ).pack(side="left", fill="x", expand=True, padx=5, ipady=3)

        # ------------------------------------------------------------
        # Summary cards
        # ------------------------------------------------------------
        cards = tk.Frame(content, bg="#dcecff")
        cards.pack(fill="x")

        # Total
        total_card = tk.Frame(
            cards, bg="#d9efff",
            highlightbackground="#9dd1fa",
            highlightthickness=1,
            height=78
        )
        total_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        total_card.pack_propagate(False)

        tk.Label(
            total_card, text="Total Spending",
            bg="#d9efff", fg="#17345f",
            font=("Arial", 11, "bold")
        ).pack(pady=(14, 0))

        self.total_label = tk.Label(
            total_card, text="$0.00",
            bg="#d9efff", fg="#123e78",
            font=("Arial", 17, "bold")
        )
        self.total_label.pack(pady=3)

        # Remaining
        remaining_card = tk.Frame(
            cards, bg="#dcf8e8",
            highlightbackground="#91dfb1",
            highlightthickness=1,
            height=78
        )
        remaining_card.pack(side="left", fill="both", expand=True, padx=(8, 0))
        remaining_card.pack_propagate(False)

        tk.Label(
            remaining_card, text="Remaining Budget",
            bg="#dcf8e8", fg="#145c35",
            font=("Arial", 11, "bold")
        ).pack(pady=(14, 0))

        self.remaining_label = tk.Label(
            remaining_card, text="$1500.00",
            bg="#dcf8e8", fg="#126536",
            font=("Arial", 17, "bold")
        )
        self.remaining_label.pack(pady=3)

        # ------------------------------------------------------------
        # Footer
        # ------------------------------------------------------------
        footer = tk.Frame(main, bg="#dcecff", height=35)
        footer.pack(fill="x", padx=32, pady=(0, 7))
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text="▥  Small Steps. Bigger Financial Freedom.",
            bg="#dcecff",
            fg="#275685",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        tk.Label(
            footer,
            text="Personal Finance Manager",
            bg="#dcecff",
            fg="#6b89a8",
            font=("Arial", 9)
        ).pack(side="right")

        # Recalculate table sizing whenever the window is resized.
        self.root.bind("<Configure>", self.on_window_resize, add="+")

    def on_window_resize(self, event):
        """Keep the expense table readable as the application window changes size."""
        if event.widget is not self.root or not hasattr(self, "tree"):
            return

        available = max(event.width - 35, 420)
        weights = [0.24, 0.30, 0.14, 0.14, 0.18]
        columns = ("Date", "Description", "Amount", "Category", "Budget")
        minimums = {"Date": 90, "Description": 110, "Amount": 75,
                    "Category": 90, "Budget": 120}

        remaining = available - sum(minimums.values())
        extra_weights = [max(0, weights[i] * available - minimums[col])
                         for i, col in enumerate(columns)]
        total_extra_weight = sum(extra_weights) or 1

        for i, col in enumerate(columns):
            width = minimums[col] + int(remaining * extra_weights[i] / total_extra_weight)
            self.tree.column(col, width=max(minimums[col], width))

        # Compact row height and typography on smaller windows.
        compact = event.width < 1000 or event.height < 700
        style = ttk.Style()
        style.configure("Finance.Treeview",
                        rowheight=26 if compact else 34,
                        font=("Arial", 9 if compact else 10))
        style.configure("Finance.Treeview.Heading",
                        font=("Arial", 9 if compact else 10, "bold"),
                        padding=5 if compact else 7)

    def draw_background(self):
        """Draw a subtle blue gradient and decorative diagonal bands."""
        self.bg_canvas.delete("all")

        # Base gradient
        height = 1000
        for y in range(height):
            ratio = y / height
            r = int(222 - (ratio * 8))
            g = int(239 - (ratio * 5))
            b = int(255 - (ratio * 1))
            self.bg_canvas.create_line(
                0, y, 2000, y,
                fill=f"#{r:02x}{g:02x}{b:02x}"
            )

        # Decorative translucent-looking bands
        self.bg_canvas.create_polygon(
            0, 650, 250, 880, 0, 1000,
            fill="#c9e5ff", outline=""
        )
        self.bg_canvas.create_polygon(
            1400, 550, 2000, 900, 2000, 1000, 1250, 1000,
            fill="#c6e3ff", outline=""
        )
        self.bg_canvas.create_polygon(
            0, 780, 360, 1000, 0, 1000,
            fill="#b8dcff", outline=""
        )

    def open_calendar_popup(self):
        """Display a selectable calendar and write the chosen date to the form."""
        # Avoid opening multiple calendar windows.
        if getattr(self, "calendar_popup", None) is not None:
            if self.calendar_popup.winfo_exists():
                self.calendar_popup.lift()
                return

        try:
            initial_date = datetime.strptime(
                self.date_entry.get(), "%Y-%m-%d"
            ).date()
        except ValueError:
            initial_date = datetime.today().date()

        self.calendar_popup = tk.Toplevel(self.root)
        self.calendar_popup.title("Select Date")
        self.calendar_popup.transient(self.root)
        self.calendar_popup.resizable(False, False)
        self.calendar_popup.configure(bg="white")

        calendar_widget = Calendar(
            self.calendar_popup,
            selectmode="day",
            year=initial_date.year,
            month=initial_date.month,
            day=initial_date.day,
            date_pattern="yyyy-mm-dd",
            showweeknumbers=False,
            background="#174f8c",
            foreground="white",
            headersbackground="#e8f2fc",
            headersforeground="#17345f",
            selectbackground="#1682e8",
            selectforeground="white",
            normalbackground="white",
            normalforeground="#17345f",
            weekendbackground="#f0f6fd",
            weekendforeground="#17345f",
            othermonthbackground="#f7f9fc",
            othermonthforeground="#9aa9b8"
        )
        calendar_widget.pack(padx=10, pady=10)

        def choose_date(event=None):
            selected_date = calendar_widget.get_date()
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, selected_date)
            self.calendar_popup.destroy()
            self.calendar_popup = None
            self.refresh_month_view()

        calendar_widget.bind("<<CalendarSelected>>", choose_date)

        ttk.Button(
            self.calendar_popup,
            text="Select Date",
            command=choose_date
        ).pack(pady=(0, 10))

        self.calendar_popup.update_idletasks()
        x = self.calendar_dropdown_button.winfo_rootx()
        y = self.calendar_dropdown_button.winfo_rooty() + self.calendar_dropdown_button.winfo_height()
        self.calendar_popup.geometry(f"+{x}+{y}")

    def get_selected_month(self):
        """Return the month selected in the date picker as YYYY-MM."""
        selected_date = datetime.strptime(
            self.date_entry.get(), "%Y-%m-%d"
        )
        return selected_date.strftime("%Y-%m")

    def get_monthly_expenses(self):
        """Return only expenses recorded in the selected month."""
        month = self.get_selected_month()
        return [
            expense for expense in self.expenses
            if expense.date.startswith(month)
        ]

    def refresh_month_view(self):
        """Refresh the table and totals when the selected month changes."""
        self.display_all_expenses()
        self.update_totals()

    def add_expense(self):
        description = self.description_entry.get().strip()
        amount_text = self.amount_entry.get().strip()
        category = self.category_combobox.get()

        if not description or not amount_text or not category:
            messagebox.showerror("Error", "All fields must be filled out.")
            return

        try:
            amount = float(amount_text)
            if not (0 < amount < float("inf")):
                raise ValueError
            amount = round(amount, 2)
        except ValueError:
            messagebox.showerror(
                "Error", "Amount must be a valid number greater than zero."
            )
            return

        date = self.date_entry.get()
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror(
                "Error", "Date must be in YYYY-MM-DD format."
            )
            return

        # Enforce the budget against expenses in the selected month only.
        selected_month = date[:7]
        monthly_spending = sum(
            expense.amount for expense in self.expenses
            if expense.date.startswith(selected_month)
        )
        remaining_budget = round(self.budget - monthly_spending, 2)

        if amount > remaining_budget:
            messagebox.showerror(
                "Budget Exceeded",
                f"This expense exceeds the available budget for "
                f"{selected_month}.\n\n"
                f"Available balance: ${remaining_budget:,.2f}\n"
                f"Expense amount: ${amount:,.2f}"
            )
            return

        self.expenses.append(Expense(description, amount, category, date))
        self.display_all_expenses()
        self.update_totals()

        self.description_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.save_data()

    def display_all_expenses(self):
        # Display only expenses for the month selected in the date picker.
        for item in self.tree.get_children():
            self.tree.delete(item)

        monthly_expenses = self.get_monthly_expenses()
        running_budget = self.budget

        for i, expense in enumerate(monthly_expenses):
            running_budget = round(running_budget - expense.amount, 2)
            expense_index = self.expenses.index(expense)
            self.tree.insert(
                "", tk.END,
                iid=str(expense_index),
                values=(
                    expense.date,
                    expense.description,
                    f"${expense.amount:,.2f}",
                    expense.category,
                    f"${running_budget:,.2f}"
                ),
                tags=("even" if i % 2 == 0 else "odd",)
            )

    def filter_expenses(self):
        search_text = self.search_entry.get().strip().casefold()
        selected_category = self.filter_category_combobox.get()

        for item in self.tree.get_children():
            self.tree.delete(item)

        monthly_expenses = self.get_monthly_expenses()
        running_budget = self.budget

        # Running balance includes every expense in the month, including
        # rows hidden by the search or category filter.
        for i, expense in enumerate(monthly_expenses):
            running_budget = round(running_budget - expense.amount, 2)
            description_matches = (
                    search_text in expense.description.casefold()
            )
            category_matches = (
                    selected_category == "All Categories"
                    or expense.category == selected_category
            )

            if description_matches and category_matches:
                self.tree.insert(
                    "", tk.END,
                    values=(
                        expense.date,
                        expense.description,
                        f"${expense.amount:,.2f}",
                        expense.category,
                        f"${running_budget:,.2f}"
                    ),
                    tags=("even" if i % 2 == 0 else "odd",)
                )

    def get_selected_expense_index(self):
        """Return the underlying expense index for the selected table row."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(
                "No Expense Selected",
                "Please select an expense from the table first."
            )
            return None

        try:
            return int(selection[0])
        except (TypeError, ValueError):
            messagebox.showerror(
                "Selection Error",
                "Could not identify the selected expense."
            )
            return None

    def delete_expense(self):
        """Delete the selected expense after user confirmation."""
        index = self.get_selected_expense_index()
        if index is None:
            return

        expense = self.expenses[index]
        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete this expense?\\n\\n"
            f"{expense.description}: ${expense.amount:,.2f}"
        )
        if not confirmed:
            return

        del self.expenses[index]

        # If the deleted record was being edited, leave edit mode.
        if self.editing_expense_index == index:
            self.cancel_edit()
        elif self.editing_expense_index is not None and self.editing_expense_index > index:
            self.editing_expense_index -= 1

        self.save_data()
        self.display_all_expenses()
        self.update_totals()

    def edit_expense(self):
        """Load the selected expense into the entry fields for editing."""
        index = self.get_selected_expense_index()
        if index is None:
            return

        expense = self.expenses[index]
        self.editing_expense_index = index

        self.description_entry.delete(0, tk.END)
        self.description_entry.insert(0, expense.description)

        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, f"{expense.amount:.2f}")

        self.category_combobox.set(expense.category)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, expense.date)

        self.add_button.config(
            text="Save Changes",
            command=self.save_edited_expense
        )
        self.cancel_edit_button.pack(fill="x", pady=(0, 8))

    def save_edited_expense(self):
        """Validate and save changes to the currently selected expense."""
        if self.editing_expense_index is None:
            return

        index = self.editing_expense_index
        old_expense = self.expenses[index]

        description = self.description_entry.get().strip()
        amount_text = self.amount_entry.get().strip()
        category = self.category_combobox.get()
        date = self.date_entry.get()

        if not description or not amount_text or not category:
            messagebox.showerror("Error", "All fields must be filled out.")
            return

        try:
            amount = float(amount_text)
            if not (0 < amount < float("inf")):
                raise ValueError
            amount = round(amount, 2)
        except ValueError:
            messagebox.showerror(
                "Error", "Amount must be a valid number greater than zero."
            )
            return

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror(
                "Error", "Date must be in YYYY-MM-DD format."
            )
            return

        # Check the destination month's budget, excluding the old version
        # of this expense so it is not counted twice.
        selected_month = date[:7]
        other_monthly_spending = sum(
            expense.amount
            for i, expense in enumerate(self.expenses)
            if i != index and expense.date.startswith(selected_month)
        )
        remaining_for_edited_expense = round(
            self.budget - other_monthly_spending, 2
        )

        if amount > remaining_for_edited_expense:
            messagebox.showerror(
                "Budget Exceeded",
                f"This change exceeds the available budget for "
                f"{selected_month}.\\n\\n"
                f"Available balance: ${remaining_for_edited_expense:,.2f}\\n"
                f"Edited expense: ${amount:,.2f}"
            )
            return

        self.expenses[index] = Expense(description, amount, category, date)
        self.cancel_edit()
        self.save_data()
        self.display_all_expenses()
        self.update_totals()

    def cancel_edit(self):
        """Exit edit mode and clear the entry fields."""
        self.editing_expense_index = None

        self.description_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.category_combobox.set("Food")

        self.add_button.config(
            text="＋  Add Expense",
            command=self.add_expense
        )
        self.cancel_edit_button.pack_forget()

    def clear_filters(self):
        self.search_entry.delete(0, tk.END)
        self.filter_category_combobox.set("All Categories")
        self.display_all_expenses()

    def update_totals(self):
        # Calculate spending only for the selected month.
        monthly_expenses = self.get_monthly_expenses()
        total = round(sum(expense.amount for expense in monthly_expenses), 2)

        try:
            budget = float(self.budget_entry.get().strip())
            if not (0 <= budget < float("inf")):
                raise ValueError
            budget = round(budget, 2)

            # Do not permit a budget below spending already recorded
            # for the selected month.
            if budget < total:
                messagebox.showerror(
                    "Invalid Budget",
                    f"The monthly budget cannot be lower than spending "
                    f"already recorded for {self.get_selected_month()}.\n\n"
                    f"Current spending: ${total:,.2f}\n"
                    f"Minimum budget required: ${total:,.2f}"
                )
                self.budget_entry.delete(0, tk.END)
                self.budget_entry.insert(0, f"{self.budget:.2f}")
                return

            self.budget = budget

        except (ValueError, TypeError):
            messagebox.showerror(
                "Invalid Budget",
                "Please enter a valid, non-negative budget amount."
            )
            self.budget_entry.delete(0, tk.END)
            self.budget_entry.insert(0, f"{self.budget:.2f}")
            return

        remaining = round(self.budget - total, 2)
        self.total_label.config(text=f"${total:,.2f}")
        self.remaining_label.config(text=f"${remaining:,.2f}")

        if remaining < 0:
            self.remaining_label.config(fg="#c62828")
        else:
            self.remaining_label.config(fg="#126536")

        self.display_all_expenses()
        self.save_data()

    def show_summary(self):
        # Summarize categories for the selected month only.
        category_totals = {}
        for expense in self.get_monthly_expenses():
            category_totals[expense.category] = (
                    category_totals.get(expense.category, 0) + expense.amount
            )

        if not category_totals:
            messagebox.showinfo(
                "Expense Summary",
                f"No expenses recorded for {self.get_selected_month()}."
            )
            return

        summary_text = "\n".join(
            f"{category}: ${total:,.2f}"
            for category, total in category_totals.items()
        )
        messagebox.showinfo(
            f"Expense Summary - {self.get_selected_month()}",
            summary_text
        )

    def visualize_spending(self):
        # Visualize category spending for the selected month only.
        category_totals = {}
        for expense in self.get_monthly_expenses():
            category_totals[expense.category] = (
                    category_totals.get(expense.category, 0) + expense.amount
            )

        if not category_totals:
            messagebox.showinfo(
                "Spending Visualization",
                f"No expenses recorded for {self.get_selected_month()}."
            )
            return

        categories = list(category_totals.keys())
        totals = list(category_totals.values())

        plt.figure(figsize=(7, 6))
        plt.pie(totals, labels=categories, autopct="%1.1f%%")
        plt.title(f"Spending by Category - {self.get_selected_month()}")
        plt.tight_layout()
        plt.show()

    def save_data(self):
        # Save the current expenses to a JSON file
        data = [{"date": e.date, "description": e.description, "amount": e.amount, "category": e.category} for e in
                self.expenses]
        with open("expenses.json", "w") as f:
            json.dump(data, f)

    def load_data(self):
        # Load expenses from the existing JSON file.
        if os.path.exists("expenses.json"):
            try:
                with open("expenses.json", "r", encoding="utf-8") as file:
                    data = json.load(file)

                self.expenses = [
                    Expense(
                        item["description"],
                        item["amount"],
                        item["category"],
                        item.get(
                            "date",
                            datetime.today().strftime("%Y-%m-%d")
                        )
                    )
                    for item in data
                ]
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
                messagebox.showerror(
                    "Data Loading Error",
                    f"Could not load expense data:\n{error}"
                )
                self.expenses = []
        else:
            self.expenses = []


if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceManagerApp(root)
    root.mainloop()
