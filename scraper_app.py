import tkinter as tk
from tkinter import ttk, messagebox
import requests
from bs4 import BeautifulSoup
import csv

class ScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("E-commerce Scraper")
        self.root.geometry("500x300")
        self.root.configure(bg="#f7d794")

        # Title
        tk.Label(root, text=" Product Scraper", font=("Segoe UI", 18, "bold"),
                 bg="#f7d794", fg="#0b2052").pack(pady=10)

        # URL input
        tk.Label(root, text="Enter URL:", bg="#f7d794", font=("Segoe UI", 12)).pack()
        self.url_entry = tk.Entry(root, width=50)
        self.url_entry.insert(0, "http://books.toscrape.com/catalogue/page-1.html")
        self.url_entry.pack(pady=5)

        # Buttons
        frame = tk.Frame(root, bg="#f7d794")
        frame.pack(pady=10)

        tk.Button(frame, text="Scrape", command=self.scrape,
                  font=("Segoe UI", 12), bg="#4ecdc4", fg="white").grid(row=0, column=0, padx=5)
        tk.Button(frame, text="Save CSV", command=self.save_csv,
                  font=("Segoe UI", 12), bg="#5333ed", fg="white").grid(row=0, column=1, padx=5)

        # Treeview for results
        self.tree = ttk.Treeview(root, columns=("Name", "Price", "Rating"), show="headings")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Price", text="Price")
        self.tree.heading("Rating", text="Rating")
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)

        self.products = []

    def scrape(self):
        url = self.url_entry.get().strip()
        try:
            response = requests.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            self.products = []
            for item in soup.select(".product_pod"):
                name = item.h3.a["title"]
                price = item.select_one(".price_color").text
                rating = item.p["class"][1]  # rating is stored as a class (e.g., "Three")
                self.products.append({"name": name, "price": price, "rating": rating})

            self.refresh_tree()
            messagebox.showinfo("Success", f"Scraped {len(self.products)} products!")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to scrape: {e}")

    def refresh_tree(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for product in self.products:
            self.tree.insert("", tk.END, values=(product["name"], product["price"], product["rating"]))

    def save_csv(self):
        if not self.products:
            messagebox.showwarning("Warning", "No products to save. Please scrape first.")
            return
        with open("products.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "price", "rating"])
            writer.writeheader()
            writer.writerows(self.products)
        messagebox.showinfo("Saved", "Products saved to products.csv")

# Run the app
root = tk.Tk()
app = ScraperApp(root)
root.mainloop()