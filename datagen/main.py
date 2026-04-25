import pandas as pd
import random
from datetime import datetime, timedelta

# ============================
# Configuration
# ============================
start_date = datetime(2026, 1, 1)
end_date = datetime(2026, 4, 5)

# Hierarchical structure: HOA -> SM -> Agent
hoa_list = [
    {"name": "HOA_NORTH", "code": 1001, "sms": [2001, 2002]},
    {"name": "HOA_SOUTH", "code": 1002, "sms": [2003, 2004]},
    {"name": "HOA_EAST", "code": 1003, "sms": [2005]},
    {"name": "HOA_WEST", "code": 1004, "sms": [2006, 2007, 2008]},
]

# Generate agents under each SM
sm_agent_map = {}
for hoa in hoa_list:
    for sm_code in hoa["sms"]:
        num_agents = random.randint(3, 6)
        agent_codes = [int(f"{sm_code}{i}") for i in range(1, num_agents + 1)]
        sm_agent_map[sm_code] = agent_codes

# Build reverse lookup: agent_code -> sm_code -> hoa_code
agent_to_sm = {}
sm_to_hoa = {}
for hoa in hoa_list:
    for sm_code in hoa["sms"]:
        sm_to_hoa[sm_code] = hoa["code"]
        for agent_code in sm_agent_map[sm_code]:
            agent_to_sm[agent_code] = sm_code

# ============================
# Generate rows
# ============================
rows = []
date_range = [start_date + timedelta(days=i) for i in range((end_date - start_date).days + 1)]

policy_counter = 1

for _ in range(150):
    sale_date = random.choice(date_range)
    
    # Random seller type: 70% agent, 20% SM, 10% HOA
    seller_type = random.choices(["agent", "sm", "hoa"], weights=[0.7, 0.2, 0.1])[0]
    
    if seller_type == "hoa":
        # HOA sells: all three columns get HOA code
        hoa_code = random.choice([h["code"] for h in hoa_list])
        agent_code = hoa_code
        sm_code = hoa_code
        
    elif seller_type == "sm":
        # SM sells: Agent Code = SM code, sm = SM code, hoa = their HOA
        sm_code = random.choice(list(sm_agent_map.keys()))
        agent_code = sm_code
        hoa_code = sm_to_hoa[sm_code]
        
    else:  # agent sells
        agent_code = random.choice(list(agent_to_sm.keys()))
        sm_code = agent_to_sm[agent_code]
        hoa_code = sm_to_hoa[sm_code]
    
    # Generate premium
    annual_prem = random.randint(10000, 500000)
    
    # Persistency as percentages WITH % symbol
    persist_2025 = f"{random.randint(70, 98)}%"
    persist_2026 = f"{random.randint(70, 98)}%"
    
    # Policy number
    policy_no = f"IL {2026000000 + policy_counter:010d}"
    policy_counter += 1
    
    rows.append({
        "Date": sale_date.strftime("%b %d,%Y"),
        "V_POLICY_NO": policy_no,
        "TOTAL_ANNUAL_PREM": annual_prem,
        "Agent Code": agent_code,
        "sm": sm_code,
        "hoa": hoa_code,
        "2025 persist": persist_2025,
        "2026 persist": persist_2026,
    })

# Create DataFrame
df = pd.DataFrame(rows)

# ============================
# Save to Excel
# ============================
output_file = "Book_3_generated.xlsx"
df.to_excel(output_file, index=False, sheet_name="Sheet1")

print(f"✅ Generated {len(df)} rows from {start_date.strftime('%b %d,%Y')} to {end_date.strftime('%b %d,%Y')}")
print(f"📁 Saved to: {output_file}")
print("\nFirst 10 rows:")
print(df.head(10))