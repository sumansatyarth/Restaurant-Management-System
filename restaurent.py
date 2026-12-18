
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

BG = "#FFF7ED"
ORANGE = "#FF6B00"
DARK = "#292524"

MENU = [
    ("🍕", "Pizza", "Margherita Pizza", 180),
    ("🍔", "Burger", "Cheese Burger", 120),
    ("🍟", "Snacks", "French Fries", 90),
    ("🥪", "Snacks", "Sandwich", 100),
    ("🍝", "Main Course", "White Sauce Pasta", 160),
    ("🍜", "Main Course", "Veg Noodles", 130),
    ("🥤", "Drinks", "Cold Coffee", 80),
    ("🍹", "Drinks", "Fresh Juice", 70),
    ("🍰", "Dessert", "Chocolate Cake", 110),
    ("🍦", "Dessert", "Ice Cream", 60),
]

class Restaurant:
    def __init__(self, root):
        self.root = root
        self.root.title("Food Hub - Restaurant Management")
        self.root.geometry("1150x720")
        self.root.minsize(900, 600)
        self.root.configure(bg=BG)

        self.cart = []
        self.category = "All"

        self.header()
        self.layout()
        self.show_menu()

    def button(self, parent, text, command):
        b = tk.Label(
            parent, text=text, bg=ORANGE, fg="white",
            font=("Arial", 10, "bold"), padx=12, pady=10,
            cursor="hand2"
        )
        b.bind("<Button-1>", lambda e: command())
        b.bind("<Enter>", lambda e: b.config(bg="#CC5500"))
        b.bind("<Leave>", lambda e: b.config(bg=ORANGE))
        return b

    def header(self):
        top = tk.Frame(self.root, bg=DARK, height=65)
        top.pack(fill="x")
        tk.Label(
            top, text="🍴 FOOD HUB",
            font=("Arial", 23, "bold"),
            bg=DARK, fg="white"
        ).pack(pady=15)

    def layout(self):
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=15, pady=12)

        left = tk.Frame(main, bg=BG)
        left.pack(side="left", fill="both", expand=True)

        tk.Label(
            left, text="Our Menu",
            font=("Arial", 20, "bold"), bg=BG, fg=DARK
        ).pack(anchor="w", pady=5)

        categories = tk.Frame(left, bg=BG)
        categories.pack(fill="x", pady=8)

        for c in ["All", "Pizza", "Burger", "Snacks",
                  "Main Course", "Drinks", "Dessert"]:
            self.button(
                categories, c,
                lambda x=c: self.filter_menu(x)
            ).pack(side="left", padx=2)

        container = tk.Frame(left, bg=BG)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            container, bg=BG, highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            container, orient="vertical",
            command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.menu_frame = tk.Frame(self.canvas, bg=BG)
        self.menu_window = self.canvas.create_window(
            (0, 0), window=self.menu_frame, anchor="nw"
        )

        self.menu_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(
                self.menu_window, width=e.width
            )
        )

        self.canvas.bind(
            "<Enter>",
            lambda e: self.canvas.bind_all(
                "<MouseWheel>",
                lambda event: self.canvas.yview_scroll(
                    int(-event.delta / 120), "units"
                )
            )
        )
        self.canvas.bind(
            "<Leave>",
            lambda e: self.canvas.unbind_all("<MouseWheel>")
        )

        # Cart section
        right = tk.Frame(
            main, bg="white", width=350,
            highlightbackground="#FED7AA",
            highlightthickness=1
        )
        right.pack(side="right", fill="y", padx=(15, 0))
        right.pack_propagate(False)

        tk.Label(
            right, text="🛒 Your Cart",
            font=("Arial", 19, "bold"),
            bg="white", fg=DARK
        ).pack(pady=12)

        tk.Label(
            right, text="Customer Name",
            bg="white", font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=12)

        self.name = tk.Entry(right, font=("Arial", 11))
        self.name.pack(fill="x", padx=12, pady=6)

        self.tree = ttk.Treeview(
            right, columns=("Item", "Qty", "Price"),
            show="headings", height=6
        )
        self.tree.heading("Item", text="Item")
        self.tree.heading("Qty", text="Qty")
        self.tree.heading("Price", text="Price")

        self.tree.column("Item", width=145)
        self.tree.column("Qty", width=45, anchor="center")
        self.tree.column("Price", width=75, anchor="center")
        self.tree.pack(fill="x", padx=10, pady=8)

        actions = tk.Frame(right, bg="white")
        actions.pack(fill="x", padx=10)

        self.button(
            actions, "Remove Item", self.remove
        ).pack(side="left", expand=True, fill="x", padx=3)

        self.button(
            actions, "Clear Cart", self.clear
        ).pack(side="left", expand=True, fill="x", padx=3)

        tk.Label(
            right, text="-------------------------------",
            bg="white", fg="#D6D3D1"
        ).pack(pady=5)

        self.subtotal_label = self.bill_row(right, "Subtotal")
        self.gst_label = self.bill_row(right, "GST (5%)")
        self.total_label = self.bill_row(right, "Total")

        self.button(
            right, "GENERATE BILL", self.checkout
        ).pack(fill="x", padx=12, pady=12)

    def bill_row(self, parent, title):
        row = tk.Frame(parent, bg="white")
        row.pack(fill="x", padx=15, pady=5)

        tk.Label(
            row, text=title, bg="white",
            font=("Arial", 11)
        ).pack(side="left")

        value = tk.Label(
            row, text="₹0", bg="white",
            font=("Arial", 11, "bold")
        )
        value.pack(side="right")
        return value

    def show_menu(self):
        for widget in self.menu_frame.winfo_children():
            widget.destroy()

        items = [
            item for item in MENU
            if self.category == "All" or item[1] == self.category
        ]

        for i, item in enumerate(items):
            emoji, category, name, price = item

            card = tk.Frame(
                self.menu_frame, bg="white",
                highlightbackground="#FED7AA",
                highlightthickness=1
            )
            card.grid(
                row=i // 2, column=i % 2,
                padx=8, pady=8, sticky="nsew"
            )

            tk.Label(
                card, text=emoji, font=("Arial", 30),
                bg="white"
            ).pack(pady=5)

            tk.Label(
                card, text=name, font=("Arial", 12, "bold"),
                bg="white", fg=DARK
            ).pack()

            tk.Label(
                card, text=f"₹{price}",
                font=("Arial", 12, "bold"),
                bg="white", fg="#EA580C"
            ).pack(pady=5)

            self.button(
                card, "ADD TO CART +",
                lambda x=item: self.add(x)
            ).pack(fill="x", padx=10, pady=8)

        self.menu_frame.grid_columnconfigure(0, weight=1)
        self.menu_frame.grid_columnconfigure(1, weight=1)

    def filter_menu(self, category):
        self.category = category
        self.show_menu()

    def add(self, item):
        for cart_item in self.cart:
            if cart_item[0][2] == item[2]:
                cart_item[1] += 1
                self.update_cart()
                return

        self.cart.append([item, 1])
        self.update_cart()

    def update_cart(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        subtotal = 0

        for item, qty in self.cart:
            price = item[3] * qty
            subtotal += price
            self.tree.insert(
                "", "end",
                values=(item[2], qty, f"₹{price}")
            )

        gst = subtotal * 0.05
        total = subtotal + gst

        self.subtotal_label.config(text=f"₹{subtotal:.2f}")
        self.gst_label.config(text=f"₹{gst:.2f}")
        self.total_label.config(text=f"₹{total:.2f}")

    def remove(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning("Warning", "Select an item first")
            return

        name = self.tree.item(selected[0])["values"][0]

        for cart_item in self.cart:
            if cart_item[0][2] == name:
                cart_item[1] -= 1
                if cart_item[1] == 0:
                    self.cart.remove(cart_item)
                break

        self.update_cart()

    def clear(self):
        self.cart.clear()
        self.update_cart()

    def checkout(self):
        if not self.cart:
            messagebox.showwarning("Empty Cart", "Please add items first")
            return

        customer = self.name.get().strip()

        if not customer:
            messagebox.showwarning(
                "Customer Name", "Please enter customer name"
            )
            return

        subtotal = sum(item[0][3] * item[1] for item in self.cart)
        gst = subtotal * 0.05
        total = subtotal + gst

        bill = "             FOOD HUB\n"
        bill += "          Restaurant Bill\n"
        bill += "-" * 35 + "\n"
        bill += f"Customer: {customer}\n"
        bill += f"Date: {datetime.now():%d-%m-%Y %H:%M}\n"
        bill += "-" * 35 + "\n"

        for item, qty in self.cart:
            bill += f"{item[2]} x {qty} = ₹{item[3]*qty}\n"

        bill += "-" * 35 + "\n"
        bill += f"Subtotal: ₹{subtotal:.2f}\n"
        bill += f"GST (5%): ₹{gst:.2f}\n"
        bill += f"TOTAL: ₹{total:.2f}\n"
        bill += "-" * 35 + "\n"
        bill += "       Thank you! Visit Again."

        self.receipt_window(bill)

        with open("restaurant_bills.txt", "a", encoding="utf-8") as f:
            f.write(bill + "\n\n")

        self.cart.clear()
        self.name.delete(0, "end")
        self.update_cart()

    def receipt_window(self, bill):
        win = tk.Toplevel(self.root)
        win.title("Your Bill")
        win.geometry("420x500")
        win.configure(bg="white")

        tk.Label(
            win, text="BILL RECEIPT",
            font=("Arial", 18, "bold"),
            bg="white"
        ).pack(pady=15)

        receipt = tk.Text(
            win, font=("Courier", 11),
            width=42, height=18
        )
        receipt.pack(padx=15, pady=10)
        receipt.insert("1.0", bill)
        receipt.config(state="disabled")

        def save_bill():
            path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text File", "*.txt")]
            )
            if path:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(bill)
                messagebox.showinfo("Saved", "Bill saved successfully!")

        self.button(
            win, "SAVE BILL", save_bill
        ).pack(fill="x", padx=25, pady=5)

        self.button(
            win, "CLOSE", win.destroy
        ).pack(fill="x", padx=25, pady=5)


root = tk.Tk()
app = Restaurant(root)
root.mainloop()
