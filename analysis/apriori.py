import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules


#konekcija ka bazi
username = "root"
password = "mysql123"
host = "localhost"
port = 3306
database = "saobracaj_dw"

engine = create_engine(f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}")

# ucitavanje base kuboida
query = """
SELECT 
    f.datum_id,
    v.datum,
    v.dan_u_sedmici,
    v.kvartal,
    v.godina,
    b.brojac,
    b.opstina,
    b.region,
    vz.razred_vozila,
    vz.tip_vozila,
    f.suma,
    f.vavg
FROM fact_saobracaj f
JOIN dim_vrijeme v ON f.datum_id = v.datum_id
JOIN dim_brojac b ON f.brojac_id = b.brojac_id
JOIN dim_vozilo vz ON f.vozilo_id = vz.vozilo_id
"""

df = pd.read_sql(query, engine)
print(f"Ucitano {len(df)} redova iz base kuboida.")

def day_type(day_name):
    d = str(day_name).strip().lower()
    if d in ["sub", "ned"]:
        return "Vikend"
    return "Radni dan"

def quarter_label(q):
    return f"Q{int(q)}"

# transformacija u transakcionu bazu
# Jedna transakcija = jedan dan + jedan brojac
base_cols = ["datum_id", "datum", "brojac", "opstina", "region", "dan_u_sedmici", "kvartal", "godina"]

agg_rows = []

for (datum_id, datum, brojac, opstina, region, dan_u_sedmici, kvartal, godina), group in df.groupby(base_cols):
    ukupno_vozila = group["suma"].sum()

    prosjecna_brzina = np.nan
    valid = group.dropna(subset=["vavg"])
    if not valid.empty and valid["suma"].sum() > 0:
        prosjecna_brzina = (valid["suma"] * valid["vavg"]).sum() / valid["suma"].sum()

    agg_rows.append({
        "datum_id": datum_id,
        "datum": datum,
        "brojac": brojac,
        "opstina": opstina,
        "region": region,
        "dan_u_sedmici": dan_u_sedmici,
        "kvartal": kvartal,
        "godina": godina,
        "ukupno_vozila": ukupno_vozila,
        "prosjecna_brzina": prosjecna_brzina
    })

df_tx = pd.DataFrame(agg_rows)

print(f"\nBroj transakcija: {len(df_tx)}")
print(df_tx.head())

#pragovi za svaki brojac
df_tx["traffic_label"] = df_tx.groupby("brojac")["ukupno_vozila"].transform(
    lambda x: pd.qcut(
        x,
        q=3,
        labels=[
            "Nizak nivo saobracaja",
            "Srednji nivo saobracaja",
            "Visok nivo saobracaja"
        ],
        duplicates="drop"
    )
)

df_tx["speed_label"] = pd.cut(
    df_tx["prosjecna_brzina"],
    bins=[0, 55, 65, 200],
    labels=[
        "Spori tempo voznje",
        "Srednji tempo voznje",
        "Brzi tempo voznje"
    ]
)


print("\nGranice za nivo saobracaja (ukupno vozila):")
traffic_bounds = df_tx.groupby("brojac")["ukupno_vozila"].quantile([0.33, 0.66]).unstack()
traffic_bounds.columns = ["33%", "66%"]
print(traffic_bounds)


print("\nGranice za tempo voznje (fiksne):")
print("0 - 55   -> Spori tempo voznje")
print("55 - 65  -> Srednji tempo voznje")
print("65+      -> Brzi tempo voznje")

# kreiranje itema za svaku transakciju
transactions = []
transactions_meta = []

for _, row in df_tx.iterrows():
    items = [
        quarter_label(row["kvartal"]),
        day_type(row["dan_u_sedmici"]),
        str(row["region"]),
        str(row["traffic_label"]),
        str(row["speed_label"])
    ]

    items = sorted(items)

    transaction_id = f"{pd.to_datetime(row['datum']).strftime('%Y-%m-%d')}_{row['brojac']}"

    transactions.append(items)
    transactions_meta.append({
        "transaction_id": transaction_id,
        "datum": row["datum"],
        "brojac": row["brojac"],
        "opstina": row["opstina"],
        "region": row["region"],
        "items": ", ".join(items)
    })

transactions_df = pd.DataFrame(transactions_meta)
transactions_df.to_csv("transakciona_baza.csv", index=False, encoding="utf-8-sig")

# one-hot encoding za apriori
te = TransactionEncoder()
df_encoded = pd.DataFrame(te.fit(transactions).transform(transactions), columns=te.columns_)

# apriori sa vise pragove min_support
min_support_values = [0.02, 0.05, 0.10, 0.15, 0.20]

min_confidence = 0.6

for min_sup in min_support_values:
    frequent_itemsets = apriori(df_encoded, min_support=min_sup, use_colnames=True)
    
    frequent_itemsets_for_rules = frequent_itemsets.copy()
    
    frequent_itemsets["length"] = frequent_itemsets["itemsets"].apply(len)
    frequent_itemsets["itemsets"] = frequent_itemsets["itemsets"].apply(lambda x: ", ".join(sorted(list(x))))
    frequent_itemsets = frequent_itemsets.sort_values(by=["support", "length"], ascending=[False, False]).reset_index(drop=True)
    
    frequent_itemsets[["support", "length", "itemsets"]].to_csv(f"0_{int(min_sup*100):02d}.csv", index=False, encoding="utf-8-sig")
    
    rules = association_rules(frequent_itemsets_for_rules, metric="confidence", min_threshold=min_confidence)
    
    if not rules.empty:
        rules["antecedents"] = rules["antecedents"].apply(lambda x: ", ".join(sorted(list(x))))
        rules["consequents"] = rules["consequents"].apply(lambda x: ", ".join(sorted(list(x))))
        rules = rules.sort_values(by="support", ascending=False).reset_index(drop=True)
        rules[["antecedents", "consequents", "support", "confidence"]].to_csv(f"rules_0_{int(min_sup*100):02d}.csv", index=False, encoding="utf-8-sig")