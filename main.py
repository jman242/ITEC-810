# finance_manager.py

import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from datetime import datetime
from tkcalendar import DateEntry
import json
import os
import matplotlib.pyplot as plt
import shutil
import uuid
import csv


# Expense Class to represent individual expenses
class Expense:
    def __init__(self, description, amount, category, date, receipt_path=None):
        self.description = description
        self.amount = float(amount)
        self.category = category
        self.date = date
        self.receipt_path = receipt_path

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
        style.theme_use("default")

        style.configure(
            "Finance.Treeview",
            background="#ffffff",
            foreground="#142d55",
            fieldbackground="#ffffff",
            rowheight=32,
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
        self.header = tk.Frame(main, bg="#174f8c", height=78)
        header = self.header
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
        self.content = tk.Frame(main, bg="#dcecff")
        content = self.content
        content.pack(fill="both", expand=True, padx=18, pady=12)

        # ------------------------------------------------------------
        # Top entry card
        # ------------------------------------------------------------
        self.entry_card = tk.Frame(
            content,
            bg="#f8fbff",
            highlightbackground="#c4dcf4",
            highlightthickness=1
        )
        entry_card = self.entry_card
        entry_card.pack(fill="x", pady=(0, 18))
        entry_card.configure(height=205)
        entry_card.pack_propagate(False)

        # Finance icon/message
        self.intro = tk.Frame(entry_card, bg="#f8fbff", width=210)
        intro = self.intro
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
        self.form = tk.Frame(entry_card, bg="#f8fbff")
        form = self.form
        form.pack(side="left", fill="both", expand=True, padx=8, pady=5)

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
        self.date_entry = DateEntry(
            form,
            date_pattern="yyyy-mm-dd"
        )
        self.date_entry.grid(
            row=3,
            column=1,
            sticky="ew",
            pady=7
        )
        #update month view
        self.date_entry.bind(
            "<<DateEntrySelected>>",
            lambda event: (
                self.update_month_label(),
                self.refresh_month_view()
            )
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
        self.table_card = tk.Frame(
            content,
            bg="#ffffff",
            highlightbackground="#b9d5f2",
            highlightthickness=1,
            height=300
        )
        table_card = self.table_card
        table_card.pack(fill="both", expand=True, pady=(0, 10))
        table_card.pack_propagate(False)

        table_header = tk.Frame(table_card, bg="#174f8c", height=38)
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
        ####Month header and advance/decrement month -- set to the right of the Search & Filter Controls
        # ------------------------------------------------------------
        tk.Frame( filter_area, bg="white").pack(side="left", fill="x", expand=True)
            #The following reads right to left due to the right alignment.
        #month increment
        ttk.Button( filter_area, text="Next ->", command=self.next_month).pack( side="right", padx=5)
        #identify month and year
        self.month_label = tk.Label( filter_area, text="",bg="white", fg="black", font=( "Arial", 11, "bold"))
        self.month_label.pack( side="right", padx=10)
        #month decrement
        ttk.Button( filter_area, text="<- Previous", command=self.previous_month).pack( side="right", padx=5)

        #update frame
        self.update_month_label()
        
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
        # Receipt Attachment Buttons
        # ------------------------------------------------------------
        self.receipt_actions = tk.Frame(content, bg="#dcecff")
        receipt_actions = self.receipt_actions
        receipt_actions.pack(fill="x", pady=(0, 10))

        ttk.Button(
            receipt_actions,
            text="Attach Receipt",
            command=self.attach_receipt
        ).pack(side="left", padx=5)

        ttk.Button(
            receipt_actions,
            text="View Receipt",
            command=self.view_receipt
        ).pack(side="left", padx=5)

        ttk.Button(
            receipt_actions,
            text="Delete Receipt",
            command=self.delete_receipt
        ).pack(side="left", padx=5)

        # ------------------------------------------------------------
        # Action buttons
        # ------------------------------------------------------------
        self.actions = tk.Frame(content, bg="#dcecff")
        actions = self.actions
        actions.pack(fill="x", pady=(0, 17))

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
            actions,
            text="◔  Show Summary",
            command=self.show_summary,
            style="Summary.TButton"
        ).pack(side="left", fill="x", expand=True, padx=10, ipady=3)

        ttk.Button(
            actions, 
            text="▥  Visualize Spending",
            command=self.visualize_spending,
            style="Visualize.TButton"
        ).pack(side="left", fill="x", expand=True, padx=(10, 0), ipady=3)

        # ------------------------------------------------------------
        # Summary cards
        # ------------------------------------------------------------
        self.cards = tk.Frame(content, bg="#dcecff")
        cards = self.cards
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
        self.footer = tk.Frame(main, bg="#dcecff", height=35)
        footer = self.footer
        footer.pack(fill="x", padx=18, pady=(0, 4))
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text="▥  Small Steps. Bigger Financial Freedom.",
            bg="#dcecff",
            fg="#275685",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        ttk.Button(footer, text="Export table view to CSV", command=self.export_visible_data).pack(side="right",
                                                                                                   padx=(10, 0))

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
        """Adapt spacing, card heights, and table density to the available window."""
        if event.widget is not self.root or not hasattr(self, "tree"):
            return

        width = max(event.width, 1)
        height = max(event.height, 1)
        compact = width < 1100 or height < 760
        very_compact = width < 900 or height < 680

        # Reduce outer whitespace first so all feature controls remain visible.
        horizontal_pad = 10 if very_compact else (14 if compact else 18)
        vertical_pad = 5 if very_compact else (8 if compact else 12)
        self.content.pack_configure(
            padx=horizontal_pad,
            pady=vertical_pad
        )

        # Compress the entry form while preserving all four input rows.
        entry_height = 166 if very_compact else (190 if compact else 205)
        self.entry_card.configure(height=entry_height)
        form_pad_y = 2 if very_compact else (4 if compact else 5)
        self.form.pack_configure(pady=form_pad_y)

        # Compact fonts and spacing for the expense table and action controls.
        style = ttk.Style()
        style.configure(
            "Finance.Treeview",
            rowheight=22 if very_compact else (26 if compact else 34),
            font=("Arial", 8 if very_compact else (9 if compact else 10))
        )
        style.configure(
            "Finance.Treeview.Heading",
            font=("Arial", 8 if very_compact else (9 if compact else 10), "bold"),
            padding=3 if very_compact else (4 if compact else 7)
        )

        # Keep the intro panel and right-side budget panel from consuming excess width.
        if very_compact:
            self.intro.configure(width=115)
        elif compact:
            self.intro.configure(width=155)
        else:
            self.intro.configure(width=210)

        # Shrink the header, action gaps, summary cards, and footer on short screens.
        self.header.configure(height=58 if compact else 78)
        self.footer.configure(height=22 if compact else 35)
        self.receipt_actions.pack_configure(pady=(0, 3 if very_compact else 6))
        self.actions.pack_configure(pady=(0, 3 if very_compact else 6))
        for card in self.cards.winfo_children():
            card.configure(height=54 if very_compact else (62 if compact else 78))

        # Keep the table as the flexible area; give it the remaining vertical space.
        table_height = 110 if very_compact else (190 if compact else 300)
        self.table_card.configure(height=table_height)

        # Narrow screens need narrower minimums; columns share the available width.
        available = max(width - (2 * horizontal_pad) - 30, 360)
        columns = ("Date", "Description", "Amount", "Category", "Budget")
        if very_compact:
            minimums = {"Date": 72, "Description": 85, "Amount": 65,
                        "Category": 70, "Budget": 95}
            weights = [0.18, 0.28, 0.14, 0.14, 0.26]
        else:
            minimums = {"Date": 90, "Description": 110, "Amount": 75,
                        "Category": 90, "Budget": 120}
            weights = [0.20, 0.30, 0.14, 0.14, 0.22]

        base = sum(minimums.values())
        extra = max(0, available - base)
        for index, column in enumerate(columns):
            width_for_column = minimums[column] + int(extra * weights[index])
            self.tree.column(column, width=width_for_column)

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

    def refresh_month_view(self):
        """Refresh the table and totals when the selected month changes."""
        self.display_all_expenses()
        self.update_totals()
        
    def update_month_label(self):           ###update the header's month and year based on the selected date
        try:
            current_date = datetime.strptime( self.date_entry.get(), "%Y-%m-%d")
            #display date above table in MMMM YYYY format
            self.month_label.config( text=current_date.strftime("%B %Y") )
        except ValueError:
            #failsafe in the event there is a date that cannot be accessed
            #(IE the widget DateEntry is changed forgetting to strptime to the %Y%m%d)
            self.month_label.config(text="Unknown Month")
  
    def previous_month(self):               ###decrement month - table header
        current_date = datetime.strptime( self.date_entry.get(), "%Y-%m-%d")
        if current_date.month == 1: #Calendar year rollover from January_(n) to December_(n-1)
            new_date = current_date.replace( year=current_date.year - 1, month=12)
        else:
            new_date = current_date.replace(  month=current_date.month - 1)
        
        #update calendar, month label, and date range of expense table 
        self.date_entry.set_date(new_date)
        self.update_month_label()
        self.refresh_month_view()
    
    def next_month(self):                   ###increment month - table header
        current_date = datetime.strptime( self.date_entry.get(), "%Y-%m-%d")
        if current_date.month == 12: #Calendar year rollover from December_(n) to January_(n+1)
            new_date = current_date.replace( year=current_date.year + 1, month=1)
        else:
            new_date = current_date.replace( month=current_date.month + 1)
        #update calendar, month label, and date range of expense table 
        self.date_entry.set_date(new_date)
        self.update_month_label()
        self.refresh_month_view()

    def add_expense(self):
        # Add a new expense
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

        # expense = Expense(description, amount, category)
        date = self.date_entry.get()
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror( # update with notification feature
                "Error",
                "Date must be in YYYY-MM-DD format."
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
            
        expense = Expense(description, amount, category, date)

        self.expenses.append(expense)

        # Refresh the expense table
        self.display_all_expenses()

        # Update the spending totals
        self.update_totals()

        # Clear entries
        self.description_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)

        # Save data after adding an expense
        self.save_data()
        
        # Confirmation message
        messagebox.showinfo(
            "Expense Saved",
            f"The following expense has been saved:\n\n"
            f"Date: {date}\n"
            f"Description: {description}\n"
            f"Amount: ${amount:.2f}\n"
            f"Category: {category}"
        )

    def get_selected_month(self):
        """Return the month selected in the calendar as YYYY-MM."""
        selected_date = self.date_entry.get()

        try:
            parsed_date = datetime.strptime(selected_date, "%Y-%m-%d")
            return parsed_date.strftime("%Y-%m")
        except ValueError:
            # Fall back to the current month if the date field is invalid.
            return datetime.today().strftime("%Y-%m")

    def get_monthly_expenses(self):
        """Return only expenses belonging to the month selected in the calendar."""
        selected_month = self.get_selected_month()

        return [
            expense for expense in self.expenses
            if expense.date.startswith(selected_month)
        ]
    def display_all_expenses(self):
        # Clear existing rows before displaying expenses
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Calculate the remaining budget as expenses are displayed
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
        # Get the search text and selected category
        search_text = self.search_entry.get().strip().casefold()
        selected_category = self.filter_category_combobox.get()

        # Clear the current table rows
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Calculate the remaining budget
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
        # Clear the search field
        self.search_entry.delete(0, tk.END)

        # Reset the category selection
        self.filter_category_combobox.set("All Categories")

        # Display all expenses again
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
        # Show a summary of expenses by category
        category_totals = {}
        for expense in self.expenses:
            if expense.category not in category_totals:
                category_totals[expense.category] = 0
            category_totals[expense.category] += expense.amount

        summary_text = "\n".join([f"{category}: ${total:.2f}" for category, total in category_totals.items()])
        messagebox.showinfo("Expense Summary", summary_text)

    def visualize_spending(self):
        # Show a pie chart of expenses by category
        category_totals = {}
        for expense in self.expenses:
            if expense.category not in category_totals:
                category_totals[expense.category] = 0
            category_totals[expense.category] += expense.amount

        categories = list(category_totals.keys())
        totals = list(category_totals.values())

        plt.pie(totals, labels=categories, autopct='%1.1f%%')
        plt.title("Spending by Category")
        plt.show()

    def attach_receipt(self):
        # Get the selected expense
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Expense Selected",
                "Please select an expense before attaching a receipt."
            )
            return

        expense_index = int(selected[0])
        expense = self.expenses[expense_index]

        # Open file selection window
        file_path = filedialog.askopenfilename(
            title="Select Receipt",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png"),
                ("JPEG Files", "*.jpg *.jpeg"),
                ("PNG Files", "*.png")
            ]
        )

        if not file_path:
            return

        # Validate file format
        allowed_extensions = (".jpg", ".jpeg", ".png")

        if not file_path.lower().endswith(allowed_extensions):
            messagebox.showerror(
                "Invalid File",
                "Only JPG, JPEG, and PNG files are allowed."
            )
            return

        # Validate file size (5 MB maximum)
        max_size = 5 * 1024 * 1024

        if os.path.getsize(file_path) > max_size:
            messagebox.showerror(
                "File Too Large",
                "Receipt images cannot exceed 5 MB."
            )
            return

        # Create receipts folder if it does not exist
        os.makedirs("receipts", exist_ok=True)

        # Generate a unique filename
        extension = os.path.splitext(file_path)[1].lower()
        new_filename = str(uuid.uuid4()) + extension

        destination = os.path.join("receipts", new_filename)

        try:
            # Copy receipt into application folder
            shutil.copy2(file_path, destination)

            # Remove previous receipt if one exists
            if expense.receipt_path and os.path.exists(expense.receipt_path):
                os.remove(expense.receipt_path)

            # Save receipt path to expense
            expense.receipt_path = destination

            self.save_data()

            messagebox.showinfo(
                "Receipt Attached",
                "Receipt successfully attached to the selected expense."
            )

        except OSError as error:
            messagebox.showerror(
                "Attachment Error",
                f"Unable to attach receipt: {error}"
            )


    def view_receipt(self):
        # Get selected expense
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Expense Selected",
                "Please select an expense."
            )
            return

        expense_index = int(selected[0])
        expense = self.expenses[expense_index]

        # Check whether receipt exists
        if not expense.receipt_path:
            messagebox.showinfo(
                "No Receipt",
                "There is no receipt attached to this expense."
            )
            return

        if not os.path.exists(expense.receipt_path):
            messagebox.showerror(
                "Receipt Not Found",
                "The attached receipt file could not be found."
            )
            return

        # Open receipt using the computer's default image viewer
        try:
            if hasattr(os, "startfile"):
                os.startfile(os.path.abspath(expense.receipt_path))
            else:
                import webbrowser
                webbrowser.open(
                    "file://" + os.path.abspath(expense.receipt_path)
                )

        except OSError as error:
            messagebox.showerror(
                "Unable to Open Receipt",
                str(error)
            )

    def delete_receipt(self):
        # Get selected expense
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Expense Selected",
                "Please select an expense."
            )
            return

        expense_index = int(selected[0])
        expense = self.expenses[expense_index]

        # Check whether receipt exists
        if not expense.receipt_path:
            messagebox.showinfo(
                "No Receipt",
                "There is no receipt attached to this expense."
            )
            return

        # Confirm deletion
        confirm = messagebox.askyesno(
            "Delete Receipt",
            "Are you sure you want to delete this receipt?"
        )

        if not confirm:
            return

        try:
            # Delete the image file
            if os.path.exists(expense.receipt_path):
                os.remove(expense.receipt_path)

            # Remove receipt reference from expense
            expense.receipt_path = None

            self.save_data()

            messagebox.showinfo(
                "Receipt Deleted",
                "Receipt successfully deleted."
            )

        except OSError as error:
            messagebox.showerror(
                "Deletion Error",
                f"Unable to delete receipt: {error}"
            )
    
    def export_visible_data(self): #CSV
        #default filename YYYY_MM_DD_HHMMSS.csv
        default_filename = datetime.now().strftime("%Y_%m_%d_%H%M%S.csv")
        #path and details
        file_path = filedialog.asksaveasfilename(
            title="Export Expenses", initialfile=default_filename, defaultextension=".csv", filetypes=[ ("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(["Date", "Description", "Amount", "Category"])
                for item in self.tree.get_children():
                    writer.writerow(self.tree.item(item)["values"])
            messagebox.showinfo( "Export Successful", f"Expenses exported to \n{file_path}")
        except OSError as error:
            messagebox.showerror("Creation of the CSV failed.", f"Unable to export data:\n{error}")
    
    def save_data(self):
        # Save expenses and receipt attachments to JSON
        data = [
            {
                "date": e.date,
                "description": e.description,
                "amount": e.amount,
                "category": e.category,
                "receipt_path": e.receipt_path
            }
            for e in self.expenses
        ]

        with open("expenses.json", "w") as f:
            json.dump(data, f, indent=4)

    def load_data(self):
        # Load expenses from JSON
        if os.path.exists("expenses.json"):
            with open("expenses.json", "r") as f:
                data = json.load(f)

            self.expenses = [
                Expense(
                    d["description"],
                    d["amount"],
                    d["category"],
                    d.get(
                        "date",
                        datetime.today().strftime("%Y-%m-%d")
                    ),
                    d.get("receipt_path")
                )
                for d in data
            ]
        else:
            self.expenses = []

if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceManagerApp(root)
    root.mainloop()
