import pandas as pd
import numpy as np
import random
import string
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)

# Generate dates for 2 years
start_date = datetime(2019, 8, 19)
end_date = datetime(2026, 11, 15)
date_range = pd.date_range(start=start_date, end=end_date, freq='D')

# Initialize data with zeros
n_days = len(date_range)
data = {
    'Total_requests': 1000,
    'Approved_total': 850,
    'Approved_fullyfilled': 700,
    'Approved_partiallyfilled': 100,
    'Approved_without_fill_data': 50,
    'Rejected_total': 100,
    'Pending_total': 50,
    'Short_code': np.array([
        ''.join(random.choices(string.ascii_uppercase, k=5))
        for _ in range(n_days)
    ])
}


###
# Create DataFrame

df = pd.DataFrame({
    'DATE': date_range,
    'Short_code': [
        ''.join(random.choices(string.ascii_uppercase, k=5))
        for _ in range(n_days)
    ]
})
# Function to generate growth
def generate_growth(start, end, days):
    return np.linspace(start, end, days)

# Generate growth patterns
growth_data = {
    'Total_requests': generate_growth(1000, 5000, n_days),
    'Approved_total': generate_growth(850, 4250, n_days),
    'Approved_fullyfilled': generate_growth(700, 3500, n_days),
    'Approved_partiallyfilled': generate_growth(100, 500, n_days),
    'Approved_without_fill_data': generate_growth(50, 250, n_days),
    'Rejected_total': generate_growth(100, 300, n_days),
    'Pending_total': generate_growth(50, 400, n_days)
}

for col, values in growth_data.items():
    random_factor = np.random.normal(1, 0.1, n_days)
    df[col] = np.maximum(0, (values * random_factor).astype(int))



# Ensure integer values
for col in df.columns:
    if col != 'Short_code':
        df[col] = df[col].astype(int)


# Ensure no negative values
df[df.select_dtypes(include=[np.number]).columns] = df.select_dtypes(include=[np.number]).clip(lower=0)

# Save to CSV
df.to_csv('Aggregated_Data.csv', index=False)