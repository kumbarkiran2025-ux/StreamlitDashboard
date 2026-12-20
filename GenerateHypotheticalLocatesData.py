import pandas as pd
import numpy as np
import random
import string
from datetime import datetime

# -----------------------------
# Configuration
# -----------------------------
NUM_LOCATES = 10000
NUM_CLIENT_GROUPS = 2000
NUM_SECURITIES = 500

np.random.seed(42)
random.seed(42)

# -----------------------------
# Helper Functions
# -----------------------------
def random_shortcode():
    """Generate random uppercase string of length 5-7."""
    length = random.randint(5, 7)
    return ''.join(random.choices(string.ascii_uppercase, k=length))

# Country Master
country_mapping = {
    "US": "USA",
    "IN": "India",
    "GB": "United Kingdom",
    "CA": "Canada",
    "AU": "Australia",
    "DE": "Germany",
    "FR": "France",
    "JP": "Japan",
    "SG": "Singapore",
    "CH": "Switzerland"
}

country_codes = list(country_mapping.keys())

# -----------------------------
# Table 1: LOCATE
# -----------------------------
locate_ids = np.arange(1, NUM_LOCATES + 1)

client_locate_group_ids = np.random.randint(
    1,
    NUM_CLIENT_GROUPS + 1,
    NUM_LOCATES
)

statuses = ["approved", "rejected", "pending"]

locate_df = pd.DataFrame({
    "locate_id": locate_ids,
    "client_locate_group_id": client_locate_group_ids,
    "locate_status": np.random.choice(
        statuses,
        NUM_LOCATES,
        p=[0.7, 0.1, 0.2]
    ),
    "short_code": [random_shortcode() for _ in range(NUM_LOCATES)],
    "quantity": np.random.randint(
        100,
        100001,
        NUM_LOCATES
    ),
    "advised_quantity": np.random.randint(
        0,
        100001,
        NUM_LOCATES
    ),
    "country_code": np.random.choice(
        country_codes,
        NUM_LOCATES
    ),
    "created_datetime": pd.to_datetime(
        np.random.randint(
            pd.Timestamp("2023-01-01").value // 10**9,
            pd.Timestamp("2026-12-31").value // 10**9,
            NUM_LOCATES
        ),
        unit="s"
    )
})

# -----------------------------
# Table 2: CLIENT_LOCATE_GROUP
# -----------------------------

# Use a representative shortcode from Locate table
group_shortcode_map = (
    locate_df.groupby("client_locate_group_id")["short_code"]
    .first()
    .reset_index()
)

client_locate_group_df = group_shortcode_map.rename(
    columns={
        "short_code": "pcs_order_cpty_code"
    }
)

# -----------------------------
# Table 3: SECURITY
# -----------------------------

security_codes = [
    "AMZN", "GOOGL", "AAPL", "MSFT", "META",
    "NFLX", "TSLA", "NVDA", "AMD", "INTC",
    "ORCL", "IBM", "SAP", "ADBE", "CSCO",
    "UBER", "SHOP", "BABA", "SONY", "TSM"
]

security_df = pd.DataFrame({
    "security_code": np.random.choice(
        security_codes,
        NUM_SECURITIES
    ),
    "listing_id": np.random.randint(
        100000,
        200001,
        NUM_SECURITIES
    ),
    "country_code": np.random.choice(
        country_codes,
        NUM_SECURITIES
    )
})

security_df["country_of_quotation"] = (
    security_df["country_code"]
    .map(country_mapping)
)

# Reorder columns
security_df = security_df[
    [
        "security_code",
        "listing_id",
        "country_of_quotation",
        "country_code"
    ]
]

# -----------------------------
# Display Sample Data
# -----------------------------
print("\nLOCATE TABLE")
print(locate_df.head())

print("\nCLIENT LOCATE GROUP TABLE")
print(client_locate_group_df.head())

print("\nSECURITY TABLE")
print(security_df.head())

# -----------------------------
# Save to CSV
# -----------------------------
locate_df.to_csv("locate.csv", index=False)
client_locate_group_df.to_csv(
    "client_locate_group.csv",
    index=False
)
security_df.to_csv(
    "security.csv",
    index=False
)

print("\nCSV files created successfully.")