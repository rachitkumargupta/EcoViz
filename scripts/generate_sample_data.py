import os
import random
import datetime
import numpy as np
import pandas as pd

# Set fixed seeds for reproducibility
random.seed(42)
np.random.seed(42)

# Ensure directory exists
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# Configurations
NUM_CUSTOMERS = 10000
NUM_PRODUCTS = 1000
NUM_REVIEWS = 25000
NUM_SESSIONS = 50000
NUM_TRANSACTIONS = 50000

print("Generating synthetic dataset...")

# --- 1. Customers ---
customer_ids = [f"C{str(i).zfill(5)}" for i in range(NUM_CUSTOMERS)]

start_date = datetime.date(2020, 1, 1)
end_date = datetime.date(2023, 12, 31)
date_range_days = (end_date - start_date).days

signup_dates = [start_date + datetime.timedelta(days=random.randint(0, date_range_days)) for _ in range(NUM_CUSTOMERS)]
ages = np.random.randint(18, 76, size=NUM_CUSTOMERS)
genders = random.choices(["M", "F", "Prefer not to say"], weights=[45, 45, 10], k=NUM_CUSTOMERS)
countries = random.choices(["US", "FR", "BR", "GB", "DE", "IN", "JP", "CA", "AU"], weights=[40, 15, 12, 10, 8, 5, 4, 3, 3], k=NUM_CUSTOMERS)
segments = random.choices(["Regular", "Premium", "VIP"], weights=[65, 25, 10], k=NUM_CUSTOMERS)
is_churned = random.choices([0, 1], weights=[83, 17], k=NUM_CUSTOMERS)

# Lifetime value correlates with segment
ltv = []
for seg in segments:
    if seg == "VIP":
        ltv.append(round(np.random.lognormal(8.0, 0.5), 2)) # ~3000
    elif seg == "Premium":
        ltv.append(round(np.random.lognormal(7.2, 0.4), 2)) # ~1300
    else:
        ltv.append(round(np.random.lognormal(6.5, 0.4), 2)) # ~650

email_opt_in = random.choices([0, 1], weights=[30, 70], k=NUM_CUSTOMERS)
has_app = random.choices([0, 1], weights=[44, 56], k=NUM_CUSTOMERS)

df_customers = pd.DataFrame({
    "customer_id": customer_ids,
    "signup_date": signup_dates,
    "age": ages,
    "gender": genders,
    "country": countries,
    "segment": segments,
    "is_churned": is_churned,
    "lifetime_value": ltv,
    "email_opt_in": email_opt_in,
    "has_app": has_app
})

df_customers.to_csv("data/raw/customers.csv", index=False)
print(f"Generated customers.csv: {NUM_CUSTOMERS} rows")


# --- 2. Products ---
product_ids = [f"P{str(i).zfill(4)}" for i in range(NUM_PRODUCTS)]
categories = ["Electronics", "Fashion", "Home & Kitchen", "Beauty", "Sports", "Books", "Health", "Office Supplies"]

category_brands = {
    "Electronics": ["TechCom", "VoltCore", "SoundWave", "PixelPlay", "GadgetCo"],
    "Fashion": ["StyleVibe", "TrendWear", "UrbanChic", "DenimCo", "SilkThread"],
    "Home & Kitchen": ["HomeStyle", "KitchenPro", "EcoLiving", "DecoNest", "CozyNest"],
    "Beauty": ["GlowUp", "SilkSkin", "FloraAura", "PureBliss", "GlamHour"],
    "Sports": ["FitActive", "ApexRun", "PeakSport", "TrailBlazer", "GoalLine"],
    "Books": ["InkPress", "NovelIdea", "PageTurner", "Chronicle", "Scribe"],
    "Health": ["PetLife", "WellCore", "NutriPure", "VigorLife", "PureRelief"],
    "Office Supplies": ["EcoLiving", "OfficePro", "PaperCraft", "DeskMate", "WriteLink"]
}

product_categories = random.choices(categories, weights=[25, 20, 15, 12, 10, 8, 5, 5], k=NUM_PRODUCTS)
product_brands = [random.choice(category_brands[cat]) for cat in product_categories]

# Product Price using a log-normal distribution (more low-priced products, fewer high-priced ones)
prices = []
for cat in product_categories:
    if cat == "Electronics":
        prices.append(round(float(np.clip(np.random.lognormal(5.0, 0.8), 20.0, 1500.0)), 2))
    elif cat == "Home & Kitchen":
        prices.append(round(float(np.clip(np.random.lognormal(4.0, 0.6), 10.0, 500.0)), 2))
    elif cat in ("Fashion", "Sports"):
        prices.append(round(float(np.clip(np.random.lognormal(3.8, 0.5), 8.0, 300.0)), 2))
    else:
        prices.append(round(float(np.clip(np.random.lognormal(3.2, 0.5), 3.0, 150.0)), 2))

avg_ratings = [round(float(np.clip(np.random.normal(3.9, 0.6), 1.0, 5.0)), 1) for _ in range(NUM_PRODUCTS)]
num_ratings = [int(np.random.poisson(250)) for _ in range(NUM_PRODUCTS)]
stock_quantities = np.random.randint(10, 1000, size=NUM_PRODUCTS)

# Discount percentage: 70% have no discount, 30% have 5% to 50% discount
discount_pcts = []
for _ in range(NUM_PRODUCTS):
    if random.random() < 0.7:
        discount_pcts.append(0)
    else:
        discount_pcts.append(random.choice([5, 10, 15, 20, 25, 30, 50]))

is_featured = random.choices([0, 1], weights=[90, 10], k=NUM_PRODUCTS)
weights = [round(float(np.random.exponential(1.5) + 0.1), 2) for _ in range(NUM_PRODUCTS)]

# Create realistic names
product_names = []
for i, (cat, brand) in enumerate(zip(product_categories, product_brands)):
    product_names.append(f"{brand} {cat} #{i}")

df_products = pd.DataFrame({
    "product_id": product_ids,
    "product_name": product_names,
    "category": product_categories,
    "brand": product_brands,
    "price": prices,
    "avg_rating": avg_ratings,
    "num_ratings": num_ratings,
    "stock_quantity": stock_quantities,
    "discount_pct": discount_pcts,
    "is_featured": is_featured,
    "weight_kg": weights
})

df_products.to_csv("data/raw/products.csv", index=False)
print(f"Generated products.csv: {NUM_PRODUCTS} rows")


# --- 3. Transactions ---
transaction_ids = [f"T{str(i).zfill(6)}" for i in range(NUM_TRANSACTIONS)]

# Setup transaction dates in 2023 with seasonal variation (higher in Nov/Dec, lower in Summer)
dates = []
month_weights = [1.0, 0.95, 1.05, 1.0, 1.0, 0.9, 0.85, 0.9, 1.0, 1.1, 1.4, 1.6]
# normalize weights to form probabilities
month_probs = np.array(month_weights) / sum(month_weights)

# Helper to generate date in a month
def get_random_datetime_in_2023():
    m = np.random.choice(range(1, 13), p=month_probs)
    # Determine days in month
    if m in (4, 6, 9, 11):
        d = random.randint(1, 30)
    elif m == 2:
        d = random.randint(1, 28)
    else:
        d = random.randint(1, 31)
    hr = random.randint(0, 23)
    mi = random.randint(0, 59)
    se = random.randint(0, 59)
    return datetime.datetime(2023, m, d, hr, mi, se)

transaction_dates = [get_random_datetime_in_2023() for _ in range(NUM_TRANSACTIONS)]

# Sort them to be chronological
transaction_dates.sort()

# Choose customers based on segment probability (VIPs buy more often)
cust_weights = []
for row in df_customers.itertuples():
    if row.segment == "VIP":
        cust_weights.append(5.0)
    elif row.segment == "Premium":
        cust_weights.append(2.0)
    else:
        cust_weights.append(0.8)

cust_probs = np.array(cust_weights) / sum(cust_weights)
chosen_customers = np.random.choice(customer_ids, size=NUM_TRANSACTIONS, p=cust_probs)

# Choose products (featured products buy more often)
prod_weights = []
for row in df_products.itertuples():
    w = 1.0
    if row.is_featured == 1:
        w *= 3.0
    # Add category popularity weights
    if row.category == "Electronics":
        w *= 1.5
    elif row.category == "Fashion":
        w *= 1.3
    prod_weights.append(w)

prod_probs = np.array(prod_weights) / sum(prod_weights)
chosen_products = np.random.choice(product_ids, size=NUM_TRANSACTIONS, p=prod_probs)

# Prepare lists
t_cust = []
t_prod = []
t_qty = []
t_price = []
t_disc = []
t_total = []
t_ship = []
t_status = []
t_pay = []

# Map products for fast lookup
prod_map = {row.product_id: (row.price, row.discount_pct) for row in df_products.itertuples()}
# Map customers for segment
cust_map = {row.customer_id: row.segment for row in df_customers.itertuples()}

payment_methods = ["credit_card", "paypal", "apple_pay", "google_pay", "debit_card"]
pay_weights = [45, 25, 15, 10, 5]

statuses = ["completed", "refunded", "cancelled"]
status_weights = [90, 5, 5]

for idx in range(NUM_TRANSACTIONS):
    c_id = chosen_customers[idx]
    p_id = chosen_products[idx]
    
    price, discount = prod_map[p_id]
    segment = cust_map[c_id]
    
    # VIPs/Premium buy slightly larger quantities
    if segment == "VIP":
        qty = random.choices([1, 2, 3, 4, 5, 6], weights=[40, 30, 15, 8, 5, 2])[0]
    elif segment == "Premium":
        qty = random.choices([1, 2, 3, 4], weights=[60, 25, 10, 5])[0]
    else:
        qty = random.choices([1, 2, 3], weights=[80, 15, 5])[0]
        
    # Introduce discount purchase trigger (higher quantity if discounted)
    if discount > 0 and random.random() < 0.4:
        qty += 1
        
    # Calculate amount
    subtotal = qty * price
    tot = round(subtotal * (1 - discount / 100.0), 2)
    
    # Shipping cost: free over 100, else random
    if tot > 100.0:
        ship = 0.00
    else:
        ship = round(random.uniform(2.99, 9.99), 2)
        
    # Determine status
    status = random.choices(statuses, weights=status_weights)[0]
    pay_method = random.choices(payment_methods, weights=pay_weights)[0]
    
    t_cust.append(c_id)
    t_prod.append(p_id)
    t_qty.append(qty)
    t_price.append(price)
    t_disc.append(discount)
    t_total.append(tot)
    t_ship.append(ship)
    t_status.append(status)
    t_pay.append(pay_method)

df_transactions = pd.DataFrame({
    "transaction_id": transaction_ids,
    "customer_id": t_cust,
    "product_id": t_prod,
    "transaction_date": transaction_dates,
    "quantity": t_qty,
    "unit_price": t_price,
    "total_amount": t_total,
    "discount_applied": t_disc,
    "status": t_status,
    "payment_method": t_pay,
    "shipping_cost": t_ship
})

df_transactions.to_csv("data/raw/transactions.csv", index=False)
print(f"Generated transactions.csv: {NUM_TRANSACTIONS} rows")


# --- 4. Sessions ---
session_ids = [f"S{str(i).zfill(6)}" for i in range(NUM_SESSIONS)]

# Session dates distributed in 2023, matching transaction dates range
session_dates = [get_random_datetime_in_2023() for _ in range(NUM_SESSIONS)]
session_dates.sort()

# Choose customers
chosen_sess_cust = random.choices(customer_ids, k=NUM_SESSIONS)

devices = ["desktop", "mobile", "tablet"]
dev_weights = [40, 50, 10]

channels = ["direct", "organic", "social", "paid", "email"]
chan_weights = [20, 30, 20, 15, 15]

s_dev = random.choices(devices, weights=dev_weights, k=NUM_SESSIONS)
s_chan = random.choices(channels, weights=chan_weights, k=NUM_SESSIONS)

# Conversions: ~10.7% conversion rate
converted = random.choices([0, 1], weights=[89.3, 10.7], k=NUM_SESSIONS)

# Page views & duration are correlated with conversion
durations = []
pages = []
bounces = []
cart_adds = []

for idx, conv in enumerate(converted):
    if conv == 1:
        # Higher page views and duration
        pg = int(np.random.lognormal(2.5, 0.5) + 3) # ~12-25 pages
        dur = int(pg * random.uniform(30, 60))
        bounce = 0
        cart = random.randint(1, 5)
    else:
        # General browsing (can be brief or long)
        if random.random() < 0.3:
            # Bounce session
            pg = 1
            dur = random.randint(5, 45)
            bounce = 1
            cart = 0
        else:
            pg = int(np.random.lognormal(1.2, 0.6) + 1) # ~2-6 pages
            dur = int(pg * random.uniform(15, 40))
            bounce = 0
            cart = random.choices([0, 1, 2], weights=[70, 20, 10])[0]
            
    durations.append(dur)
    pages.append(pg)
    bounces.append(bounce)
    cart_adds.append(cart)

df_sessions = pd.DataFrame({
    "session_id": session_ids,
    "customer_id": chosen_sess_cust,
    "session_date": session_dates,
    "device": s_dev,
    "channel": s_chan,
    "duration_seconds": durations,
    "pages_viewed": pages,
    "converted": converted,
    "bounced": bounces,
    "cart_additions": cart_adds
})

df_sessions.to_csv("data/raw/sessions.csv", index=False)
print(f"Generated sessions.csv: {NUM_SESSIONS} rows")


# --- 5. Reviews ---
review_ids = [f"R{str(i).zfill(6)}" for i in range(NUM_REVIEWS)]
review_dates = [get_random_datetime_in_2023().date() for _ in range(NUM_REVIEWS)]
review_dates.sort()

# Selected customers and products
r_cust = random.choices(customer_ids, k=NUM_REVIEWS)
r_prod = random.choices(product_ids, k=NUM_REVIEWS)

# Prepare ratings based on product average rating
r_ratings = []
for p_id in r_prod:
    avg_r = prod_map[p_id][0] # Price, rating
    # Generate rating close to avg rating of product
    rating = int(np.clip(np.random.normal(prod_map[p_id][1], 0.8), 1, 5)) # Wait, prod_map[p_id][1] is discount.
    # Let's use df_products rating lookup
# Let's map avg rating instead
prod_rating_map = {row.product_id: row.avg_rating for row in df_products.itertuples()}

for p_id in r_prod:
    avg_r = prod_rating_map[p_id]
    rating = int(np.clip(round(np.random.normal(avg_r, 0.8)), 1, 5))
    r_ratings.append(rating)

review_texts = {
    5: ["Excellent product! Beyond expectations.", "Highly recommended, very satisfied.", "Best purchase I have made in a long time.", "Great quality, fits perfectly.", "Super fast delivery and awesome quality."],
    4: ["Good quality and works well.", "Satisfied with the purchase.", "Very nice, but delivery was a bit slow.", "Works as advertised, good value.", "Decent product, happy with it."],
    3: ["Average quality, meets expectations.", "It is okay, but has some flaws.", "Decent but could be improved.", "Nothing special, just average.", "Okay product for the price."],
    2: ["Disappointed with the quality.", "Would not recommend, broke quickly.", "Not as described, below average.", "Below expectations, poor performance.", "Mediocre product, not worth it."],
    1: ["Terrible product, waste of money.", "Defective on arrival, very bad.", "Horrible quality and service.", "Absolutely useless, do not buy.", "One of the worst items I bought."]
}

r_texts = [random.choice(review_texts[r]) for r in r_ratings]
helpful_votes = [int(np.random.exponential(5)) for _ in range(NUM_REVIEWS)]
verified_purchase = random.choices([0, 1], weights=[20, 80], k=NUM_REVIEWS)

df_reviews = pd.DataFrame({
    "review_id": review_ids,
    "customer_id": r_cust,
    "product_id": r_prod,
    "review_date": review_dates,
    "rating": r_ratings,
    "review_text": r_texts,
    "helpful_votes": helpful_votes,
    "verified_purchase": verified_purchase
})

df_reviews.to_csv("data/raw/reviews.csv", index=False)
print(f"Generated reviews.csv: {NUM_REVIEWS} rows")

print("Dataset generation completed successfully.")
