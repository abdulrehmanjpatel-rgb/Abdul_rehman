# Where Does My Money Go?
# A small spending simulator: enter income + expenses, it sorts the
# expenses into categories, predicts the end-of-month balance and
# shows which purchases were not really needed.
#
# Runs in Google Colab (paste into a cell and press run).

import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------
# Settings (change these if you want)
# ---------------------------------------------------------------

# words we look for in the description to pick a category
CATEGORIES = {
    "Rent": ["rent", "landlord"],
    "Groceries": ["supermarket", "grocery", "lidl", "aldi", "rewe", "bread"],
    "Transport": ["bus", "train", "metro", "uber", "taxi", "ticket"],
    "Bills": ["electricity", "internet", "phone", "water"],
    "Coffee & Snacks": ["coffee", "latte", "snack", "chocolate", "cookie"],
    "Food Delivery": ["delivery", "pizza", "burger", "takeaway", "lieferando"],
    "Subscriptions": ["netflix", "spotify", "gym", "subscription"],
    "Shopping": ["shirt", "shoes", "amazon", "game", "gadget"],
}

# categories that are not really needed
UNNECESSARY = ["Coffee & Snacks", "Food Delivery", "Subscriptions", "Shopping"]

# categories that only happen once a month (so we don't multiply them)
FIXED = ["Rent", "Bills"]

# anything under this amount counts as a "small purchase"
SMALL_LIMIT = 15


# ---------------------------------------------------------------
# The class
# ---------------------------------------------------------------
class SpendingTracker:

    def __init__(self, income, days_in_month=30):
        self.income = income
        self.days_in_month = days_in_month
        self.rows = []   # every expense is saved here as a small dictionary

    def categorize(self, description):
        """Look for a keyword in the description and return the category."""
        text = description.lower()
        for category in CATEGORIES:
            for word in CATEGORIES[category]:
                if word in text:
                    return category
        return "Other"

    def add_expense(self, day, description, amount):
        category = self.categorize(description)
        self.rows.append({
            "day": day,
            "description": description,
            "amount": amount,
            "category": category,
        })

    def get_data(self):
        """Return all expenses as a pandas table."""
        return pd.DataFrame(self.rows)

    def total_spent(self):
        return self.get_data()["amount"].sum()

    def by_category(self):
        data = self.get_data()
        return data.groupby("category")["amount"].sum().sort_values(ascending=False)

    def predict_balance(self):
        """Guess how much money is left at the end of the month.
        Rent/bills are counted once, the other spending is
        projected using the average per day so far."""
        data = self.get_data()
        last_day = data["day"].max()

        fixed = data[data["category"].isin(FIXED)]["amount"].sum()
        variable = data[~data["category"].isin(FIXED)]["amount"].sum()

        per_day = variable / last_day
        predicted_variable = per_day * self.days_in_month

        return self.income - fixed - predicted_variable

    def unnecessary_total(self):
        data = self.get_data()
        return data[data["category"].isin(UNNECESSARY)]["amount"].sum()

    def small_purchases(self):
        data = self.get_data()
        return data[data["amount"] < SMALL_LIMIT]

    # ---------- charts ----------
    def show_charts(self):
        data = self.get_data()
        fig, axes = plt.subplots(1, 3, figsize=(17, 5))

        # 1. spending per category
        cat = self.by_category()
        axes[0].bar(cat.index, cat.values, color="steelblue")
        axes[0].set_title("Spending by category")
        axes[0].set_ylabel("Amount")
        axes[0].tick_params(axis="x", rotation=60)

        # 2. money used over the month vs income
        daily = data.groupby("day")["amount"].sum().cumsum()
        axes[1].plot(daily.index, daily.values, marker="o", color="darkorange")
        axes[1].axhline(self.income, color="red", linestyle="--", label="Income")
        axes[1].set_title("Total spent during the month")
        axes[1].set_xlabel("Day")
        axes[1].legend()

        # 3. needed vs not needed
        wasted = self.unnecessary_total()
        needed = self.total_spent() - wasted
        axes[2].pie([needed, wasted], labels=["Needed", "Not needed"],
                    colors=["seagreen", "tomato"], autopct="%1.0f%%")
        axes[2].set_title("Needed vs not needed")

        plt.tight_layout()
        plt.show()


# ---------------------------------------------------------------
# Sample data (replace with your own)
# ---------------------------------------------------------------
tracker = SpendingTracker(income=1800)

tracker.add_expense(1, "Rent", 750)
tracker.add_expense(1, "Internet bill", 30)
tracker.add_expense(2, "Supermarket Lidl", 42.5)
tracker.add_expense(2, "Coffee latte", 4.2)
tracker.add_expense(3, "Metro ticket", 9.5)
tracker.add_expense(3, "Chocolate snack", 2.5)
tracker.add_expense(4, "Pizza delivery", 17)
tracker.add_expense(5, "Coffee latte", 4.2)
tracker.add_expense(5, "Netflix subscription", 12.99)
tracker.add_expense(6, "Spotify subscription", 10.99)
tracker.add_expense(7, "Supermarket Rewe", 38)
tracker.add_expense(7, "Coffee latte", 4.5)
tracker.add_expense(8, "Burger takeaway", 11)
tracker.add_expense(9, "Amazon gadget", 24.99)
tracker.add_expense(10, "Coffee latte", 4.2)
tracker.add_expense(10, "Cookie snack", 2.8)
tracker.add_expense(11, "Gym subscription", 29)
tracker.add_expense(12, "Pizza delivery", 18.5)
tracker.add_expense(13, "Supermarket Aldi", 35)
tracker.add_expense(14, "Coffee latte", 4.2)
tracker.add_expense(15, "Taxi", 14)
tracker.add_expense(16, "Lieferando delivery", 21)
tracker.add_expense(17, "Coffee latte", 4.5)
tracker.add_expense(18, "Shoes", 59)
tracker.add_expense(19, "Chocolate snack", 2.5)
tracker.add_expense(20, "Supermarket Lidl", 40)

# ---------------------------------------------------------------
# Results
# ---------------------------------------------------------------
print("Income:", tracker.income)
print("Spent so far:", round(tracker.total_spent(), 2))
print()

print("Spending by category:")
print(tracker.by_category().round(2))
print()

print("Not needed spending:", round(tracker.unnecessary_total(), 2))
small = tracker.small_purchases()
print("Small purchases (under", SMALL_LIMIT, "):", len(small),
      "purchases, total", round(small["amount"].sum(), 2))
print()

predicted = tracker.predict_balance()
print("Predicted balance at end of month:", round(predicted, 2))
if predicted < 0:
    print("Warning: you will run out of money before the month ends!")

tracker.show_charts()
