import numpy as np
import pandas as pd
from faker import Faker

# Initialize Faker and seed for deterministic pattern rendering
fake = Faker(["en_IN", "en_US"])
Faker.seed(42)
np.random.seed(42)

print("⚡ Initializing Ultra-High-Scale Telemetry Engine...")

# 1. Target Configurations
TARGET_ORDERS = 95000  # Generates ~250,000+ total rows due to multi-item groupings
TOTAL_COLUMNS = 105     # Massively wide structure to test low-level Polars parsing

CITIES = ["Mumbai", "Chennai", "Jaipur", "Hyderabad", "Delhi", "Pune", "Bangalore", "Ahmedabad"]
CATEGORIES = ["Electronics", "Apparel", "Home & Living"]
PRODUCTS = {
    "Electronics": ["Smart TV", "Inverter AC 1.5 Ton", "Laptop", "Wireless Earbuds", "Smartphone"],
    "Apparel": ["Running Shoes", "Leather Jacket", "Denim Jeans", "Sports T-Shirt"],
    "Home & Living": ["Ergonomic Chair", "Coffee Maker", "LED Desk Lamp", "Water Purifier"]
}

# --- Controlled Variance Probability Matrices (4% - 9% Spreads) ---
# city probabilities engineered to show clear but tight variance in pie charts
CITY_PROBS = [0.128, 0.127, 0.127, 0.126, 0.125, 0.125, 0.122, 0.120] 
CAT_PROBS = [0.38, 0.33, 0.29]
QUANTITY_VALS = [1, 2, 3, 4]
QTY_PROBS = [0.45, 0.32, 0.15, 0.08]

print("👥 Generating core customer profile pools...")
customer_pool = []
for i in range(35000):
    # Age variation tailored to create a realistic Gaussian curve centered around 34
    age_pool = int(np.clip(np.random.normal(34, 10), 18, 70))
    customer_pool.append({
        "customer_id": 3000000 + i,
        "customer_name": fake.name(),
        "city": np.random.choice(CITIES, p=CITY_PROBS),
        "age": age_pool,
        "loyalty_tier": np.random.choice([1, 2, 3], p=[0.60, 0.28, 0.12])
    })
df_customers = pd.DataFrame(customer_pool)

print("📦 Fabricating transaction matrix with custom telemetry variations...")
transaction_data = []
order_id_counter = 700000

for i in range(TARGET_ORDERS):
    order_id = order_id_counter
    order_id_counter += 1
    
    cust = df_customers.sample(1).iloc[0]
    order_date = fake.date_between(start_date="-1y", end_date="today")
    
    # Generate 1 to 5 items per order block
    num_items = np.random.choice([1, 2, 3, 4, 5], p=[0.40, 0.30, 0.15, 0.10, 0.05])
    
    # Controlled product picking based on localized category variance
    selected_cat = np.random.choice(CATEGORIES, size=num_items, p=CAT_PROBS)
    
    for category in selected_cat:
        product_name = np.random.choice(PRODUCTS[category])
        quantity = np.random.choice(QUANTITY_VALS, p=QTY_PROBS)
        base_price = np.random.randint(25, 1400)
        
        # Inject systematic pricing variance linked to customer metrics for ML Discovery
        price_modifier = 1.0 + (cust["loyalty_tier"] * 0.08)
        if cust["city"] in ["Jaipur", "Mumbai"] and category == "Electronics":
            price_modifier += 0.12  # Regional affinity modifier
            
        unit_price = round(base_price * price_modifier, 2)
        total_amount = round(unit_price * quantity, 2)
        
        transaction_data.append({
            "order_id": order_id,
            "order_date": order_date,
            "customer_id": cust["customer_id"],
            "customer_name": cust["customer_name"],
            "city": cust["city"],
            "age": cust["age"],
            "loyalty_tier": cust["loyalty_tier"],
            "product_category": category,
            "product_name": product_name,
            "unit_price": unit_price,
            "quantity": quantity,
            "total_amount": total_amount
        })

df_core = pd.DataFrame(transaction_data)

# Trim or handle edge padding to hit over the 250k row threshold perfectly
current_rows = len(df_core)
if current_rows < 252000:
    extra_needed = 252000 - current_rows
    df_extra = df_core.sample(extra_needed, replace=True)
    df_core = pd.concat([df_core, df_extra], ignore_index=True)

print(f"📊 Rows compiled: {len(df_core):,}. Appending high-dimensional padding columns...")

# 2. Add Dimensional Padding up to 105 Columns to stress-test your low-level profiling core
for col_idx in range(1, (TOTAL_COLUMNS - 11) + 1):
    col_name = f"metric_dimension_alpha_{col_idx:03d}"
    # Creating float telemetry arrays to populate the extra columns efficiently
    df_core[col_name] = np.round(np.random.uniform(10.0, 500.0, size=len(df_core)), 4)

print(f"📐 Final Data Array Shape: {df_core.shape[0]:,} Rows × {df_core.shape[1]} Columns")

# 3. Export Stream to Sheet
output_filename = "generate_data_output.xlsx"
print(f"💾 Committing memory buffers directly to {output_filename}...")

with pd.ExcelWriter(output_filename, engine="openpyxl") as writer:
    df_core.to_excel(writer, sheet_name="Telemetry_Data", index=False)

print("🚀 Generation Complete! File is fully structured for high-capacity ingestion.")