import os
import re
from datetime import timedelta
import pandas as pd
from sqlalchemy import create_engine, text


#konekcija ka bazi
username = "root"
password = "mysql123"
host = "localhost"
port = 3306
database = "saobracaj_dw"

engine = create_engine(f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}")


# vremenski opseg za koji se puni dim_vrijeme
start_date = "2024-01-01"
end_date = "2025-12-31"


nazivi_dana = ['Pon', 'Uto', 'Sri', 'Čet', 'Pet', 'Sub', 'Ned']


nazivi_mjeseca = {
    1:'Januar', 2:'Februar', 3:'Mart', 4:'April', 5:'Maj', 6:'Jun',
    7:'Jul', 8:'Avgust', 9:'Septembar', 10:'Oktobar', 11:'Novembar', 12:'Decembar'
}


datumi = pd.date_range(start=start_date, end=end_date, freq='D')
df_vrijeme = pd.DataFrame({"datum": datumi})


# kreiranje dimenzije vremena
df_vrijeme["datum_id"] = df_vrijeme["datum"].dt.strftime("%Y%m%d").astype(int)
df_vrijeme["dan"] = df_vrijeme["datum"].dt.day
df_vrijeme["dan_u_sedmici"] = df_vrijeme["datum"].dt.weekday.map(lambda x: nazivi_dana[x])
df_vrijeme["mjesec"] = df_vrijeme["datum"].dt.month
df_vrijeme["naziv_mjeseca"] = df_vrijeme["mjesec"].map(nazivi_mjeseca)
df_vrijeme["kvartal"] = df_vrijeme["datum"].dt.quarter
df_vrijeme["godina"] = df_vrijeme["datum"].dt.year


df_vrijeme = df_vrijeme[
    ["datum_id","datum","dan","dan_u_sedmici","mjesec","naziv_mjeseca","kvartal","godina"]
]


try:
    existing_vrijeme = pd.read_sql("SELECT datum_id FROM dim_vrijeme", engine)
    existing_ids = set(existing_vrijeme["datum_id"].tolist())
except:
    existing_ids = set()


new_vrijeme = df_vrijeme[~df_vrijeme["datum_id"].isin(existing_ids)]

if not new_vrijeme.empty:
    new_vrijeme.to_sql("dim_vrijeme", engine, if_exists="append", index=False, method="multi")


vozila = [
    ("A","A0","Motori"),
    ("A","A1","Putnički automobili, putnički automobili sa prikolicom"),
    ("A","A2","Kombi vozila, kombi vozila sa prikolicom"),
    ("B","B1","Laka teretna vozila, laka teretna vozila sa prikolicom"),
    ("B","B2","Srednja teretna vozila"),
    ("B","B3","Teška teretna vozila"),
    ("B","B4","Teška teretna vozila sa prikolicom"),
    ("B","B5","Tegljači"),
    ("C","C1","Autobusi"),
    ("C","C2","Zglobni autobusi"),
    ("XX","XX","Neprepoznata vozila")
]


df_vozilo = pd.DataFrame(vozila, columns=["tip_vozila","razred_vozila","opis_vozila"])


# ubacivanje razreda u bazi
try:
    existing_vozila = pd.read_sql("SELECT razred_vozila FROM dim_vozilo", engine)
    existing_classes = set(existing_vozila["razred_vozila"].tolist())
except:
    existing_classes = set()


new_vozila = df_vozilo[~df_vozilo["razred_vozila"].isin(existing_classes)]

if not new_vozila.empty:
    new_vozila.to_sql("dim_vozilo", engine, if_exists="append", index=False)


root_folder = "data"


OPSTINE_MAP = {
    'Krusevo': 'Bijelo Polje',
    'Barski most': 'Bijelo Polje',
    'Budimlja': 'Berane',
    'Vrmac': 'Kotor',
    'Kruce': 'Ulcinj',
    'Kumbor': 'Herceg Novi',
    'Karabusko polje': 'Podgorica',
    'Budos': 'Niksic',
    'Bioce': 'Podgorica',
}


def normalize_key(s):
    if s is None:
        return ""
    s = str(s).replace("_", " ").strip()
    s = re.sub(r"\s+", " ", s).lower()
    return s


normalized_opstine_map = {normalize_key(k): v for k, v in OPSTINE_MAP.items()}


kategorije_kolone = {
    "A0": ("A01", "A02"),
    "A1": ("A11", "A12"),
    "A2": ("A21", "A22"),
    "B1": ("B11", "B12"),
    "B2": ("B21", "B22"),
    "B3": ("B31", "B32"),
    "B4": ("B41", "B42"),
    "B5": ("B51", "B52"),
    "C1": ("C11", "C12"),
    "C2": ("C21", "C22"),
    "XX": ("XX1", "XX2")
}


brzine_kolone = {
    "A0": ("VA01", "VA02"),
    "A1": ("VA11", "VA12"),
    "A2": ("VA21", "VA22"),
    "B1": ("VB11", "VB12"),
    "B2": ("VB21", "VB22"),
    "B3": ("VB31", "VB32"),
    "B4": ("VB41", "VB42"),
    "B5": ("VB51", "VB52"),
    "C1": ("VC11", "VC12"),
    "C2": ("VC21", "VC22"),
    "XX": ("VXX1", "VXX2")
}


# mapa vozilo_id po razredu
vozilo_map = {}
tmp = pd.read_sql("SELECT razred_vozila, vozilo_id FROM dim_vozilo", engine)
for _, r in tmp.iterrows():
    vozilo_map[str(r['razred_vozila'])] = int(r['vozilo_id'])


KOLONE = [
    'A01','A11','A21','A02','A12','A22',
    'B11','B21','B31','B41','B51','B12','B22','B32','B42','B52',
    'C11','C21','C12','C22',
    'XX1','XX2',
    'Sum1','Sum2','Sum12',
    'VA01','VA11','VA21','VA02','VA12','VA22',
    'VB11','VB21','VB31','VB41','VB51','VB12','VB22','VB32','VB42','VB52',
    'VC11','VC21','VC12','VC22',
    'VXX1','VXX2',
    'VMIN1','VAVG1','VMAX1','VMIN2','VAVG2','VMAX2',
    'OCC1','OCC2','GAP1','GAP2'
]


TEZINE_MAP = {
    'VA01': 'A01', 'VA02': 'A02',
    'VA11': 'A11', 'VA12': 'A12',
    'VA21': 'A21', 'VA22': 'A22',
    'VB11': 'B11', 'VB12': 'B12',
    'VB21': 'B21', 'VB22': 'B22',
    'VB31': 'B31', 'VB32': 'B32',
    'VB41': 'B41', 'VB42': 'B42',
    'VB51': 'B51', 'VB52': 'B52',
    'VC11': 'C11', 'VC12': 'C12',
    'VC21': 'C21', 'VC22': 'C22',
    'VXX1': 'XX1', 'VXX2': 'XX2',
    'VAVG1': 'Sum1', 'VAVG2': 'Sum2',
}



# SCD Type 2: ako se atributi brojaca promijene, stari red se zatvara i dodaje se novi
def upsert_dim_brojac_scd2(conn, business_key, naziv, opstina, region, load_date):
    load_date_str = load_date.strftime("%Y-%m-%d") if hasattr(load_date, "strftime") else str(load_date)
    q = text("SELECT brojac_id, brojac, opstina, region, verzija FROM dim_brojac WHERE kljuc = :bk AND je_aktuelan = 1 LIMIT 1")
    cur = conn.execute(q, {"bk": business_key}).fetchone()
    if cur is None:
        # ubacivanje novog brojaca ako ne postoji
        ins = text(
            "INSERT INTO dim_brojac (kljuc, brojac, opstina, region, vazi_od, vazi_do, je_aktuelan, verzija) "
            "VALUES (:bk, :naziv, :opstina, :region, :ef, NULL, 1, 1)"
        )
        conn.execute(ins, {"bk": business_key, "naziv": naziv, "opstina": opstina, "region": region, "ef": load_date_str})
        return
    
    brojac_id   = cur[0]
    cur_naziv   = cur[1]
    cur_opstina = cur[2]
    cur_region  = cur[3]
    cur_version = cur[4] or 1
    if (str(cur_naziv) == str(naziv)) and (str(cur_opstina) == str(opstina)) and (str(cur_region) == str(region)):
        return
    
    ef_to_str = load_date_str

    # oznacavamo staru verziju kao neaktuelnu
    upd = text("UPDATE dim_brojac SET vazi_do = :ef_to, je_aktuelan = 0 WHERE brojac_id = :id")
    conn.execute(upd, {"ef_to": ef_to_str, "id": brojac_id})
    
    # ubacujemo novu verziju
    ins2 = text(
        "INSERT INTO dim_brojac (kljuc, brojac, opstina, region, vazi_od, vazi_do, je_aktuelan, verzija) "
        "VALUES (:bk, :naziv, :opstina, :region, :ef_from, NULL, 1, :ver)"
    )
    conn.execute(ins2, {"bk": business_key, "naziv": naziv, "opstina": opstina, "region": region, "ef_from": load_date_str, "ver": cur_version + 1})


def get_brojac_id_for_date(conn, business_key, fact_date):
    fact_date_str = fact_date.strftime("%Y-%m-%d") if hasattr(fact_date, "strftime") else str(fact_date)
    q = text(
        "SELECT brojac_id FROM dim_brojac "
        "WHERE kljuc = :bk AND vazi_od <= :fact_date AND (vazi_do IS NULL OR vazi_do > :fact_date) "
        "LIMIT 1"
    )
    r = conn.execute(q, {"bk": business_key, "fact_date": fact_date_str}).fetchone()
    return r[0] if r is not None else None


def weighted_avg(v1, v2, w1, w2):
    w1 = max(0.0, w1)
    w2 = max(0.0, w2)
    if w1 + w2 == 0:
        return round((v1 + v2) / 2, 2)
    
    return round((v1 * w1 + v2 * w2) / (w1 + w2), 2)


def fill_zero_days(df):
    zero_days_mask = df['Sum12'] == 0 if 'Sum12' in df.columns else pd.Series([False] * len(df))

    df = df.copy().reset_index(drop=True)
    
    df['Datum'] = pd.to_datetime(df['Datum'], format='%d/%m/%Y', errors='coerce')
    num_cols = [col for col in KOLONE if col in df.columns]

    for col in num_cols:
        df[col] = df[col].astype(float)

    valid_rows = df[~zero_days_mask].copy()

    for idx in df[zero_days_mask].index:
        current_date = df.at[idx, 'Datum']
        prev7_date = current_date - pd.Timedelta(days=7)
        next7_date = current_date + pd.Timedelta(days=7)

        prev7_row = valid_rows[valid_rows['Datum'] == prev7_date]
        next7_row = valid_rows[valid_rows['Datum'] == next7_date]

        if (not prev7_row.empty) or (not next7_row.empty):
            if not prev7_row.empty and not next7_row.empty:
                r_prev = prev7_row.iloc[0]
                r_next = next7_row.iloc[0]

                for col in num_cols:
                    v1 = pd.to_numeric(r_prev.get(col, 0), errors='coerce')
                    v2 = pd.to_numeric(r_next.get(col, 0), errors='coerce')
                    v1 = 0 if pd.isna(v1) else int(v1)
                    v2 = 0 if pd.isna(v2) else int(v2)

                    if col in TEZINE_MAP:
                        weight_col = TEZINE_MAP[col]
                        w1 = pd.to_numeric(r_prev.get(weight_col, 0), errors='coerce')
                        w2 = pd.to_numeric(r_next.get(weight_col, 0), errors='coerce')
                        w1 = 0 if pd.isna(w1) else int(w1)
                        w2 = 0 if pd.isna(w2) else int(w2)
                        df.at[idx, col] = weighted_avg(v1, v2, w1, w2)
                    else:
                        df.at[idx, col] = round((v1 + v2) / 2, 2)

            elif not prev7_row.empty:
                # ako je dostupan samo -7 dan kopiraj vrijednosti
                r_prev = prev7_row.iloc[0]
                for col in num_cols:
                    v = pd.to_numeric(r_prev.get(col, 0), errors='coerce')
                    df.at[idx, col] = 0 if pd.isna(v) else v

            else:
                # ako je dostupan samo +7 dan kopiraj vrijednosti
                r_next = next7_row.iloc[0]
                for col in num_cols:
                    v = pd.to_numeric(r_next.get(col, 0), errors='coerce')
                    df.at[idx, col] = 0 if pd.isna(v) else v

        else:
            # ako nema ni +7 ni -7 dana koristimo najblizi validni dan kao fallback
            if not valid_rows.empty:
                candidates = valid_rows.copy()
                candidates['diff'] = (candidates['Datum'] - current_date).abs()
                nearest = candidates.sort_values('diff').iloc[0]

                for col in num_cols:
                    v = pd.to_numeric(nearest.get(col, 0), errors='coerce')
                    df.at[idx, col] = 0 if pd.isna(v) else v

    return df


total_inserted = 0


# iteracija kroz fajlove po godinama i regionima
for year in sorted(os.listdir(root_folder)):
    year_path = os.path.join(root_folder, year)
    if not os.path.isdir(year_path):
        continue

    for region in sorted(os.listdir(year_path)):
        region_path = os.path.join(year_path, region)
        if not os.path.isdir(region_path):
            continue

        for file in sorted(os.listdir(region_path)):
            if not file.endswith(".xlsx"):
                continue

            filepath = os.path.join(region_path, file)

            # citanje fajla, podaci pocinju od 5. reda (header=4)
            df = pd.read_excel(filepath, header=4)
            df = df.dropna(subset=["Datum"])
            df["Datum"] = pd.to_datetime(df["Datum"], format='%d/%m/%Y', errors='coerce')
            df = df.dropna(subset=["Datum"])
            df["datum_id"] = df["Datum"].dt.strftime("%Y%m%d").astype(int)

            # kreiranje kljuca za brojace
            name_no_ext = file[:-5]
            tokens = re.split(r'[-_]', name_no_ext)
            filtered = [t for t in tokens if not re.search(r'\d', t) and t.lower() not in ('dana','dan','days')]

            if not filtered:
                continue

            raw = " ".join(filtered).strip()
            key = normalize_key(raw)
            display = raw.capitalize()
            regija = region.capitalize()
            opstina = normalized_opstine_map.get(key, "Nepoznato")
            first_date = df['Datum'].min().date()

            with engine.begin() as conn:
                upsert_dim_brojac_scd2(conn, key, display, opstina, regija, first_date)
                brojac_id = get_brojac_id_for_date(conn, key, first_date)

            if brojac_id is None:
                continue

            print(f"Obrada: {display} ({year})")

            if 'Sum12' in df.columns:
                df['Sum12'] = pd.to_numeric(df['Sum12'], errors='coerce').fillna(0)

            # punjenje nultih dana prije punjenja fact tabele
            df = fill_zero_days(df)

            rows_to_insert = []

            # za svaki dan i svaki razred vozila racunamo sumu i prosjecnu brzinu
            for _, row in df.iterrows():
                for razred, count_cols in kategorije_kolone.items():
                    speed_cols = brzine_kolone.get(razred, ())
                    counts = []

                    for c in count_cols:
                        val = pd.to_numeric(row.get(c, 0), errors='coerce')
                        counts.append(0 if pd.isna(val) else int(val))

                    suma = sum(counts)
                    numerator = 0

                    for i, c in enumerate(count_cols):
                        cnt = counts[i]
                        sp = None
                        if i < len(speed_cols):
                            sp_val = pd.to_numeric(row.get(speed_cols[i], None), errors='coerce')
                            sp = None if pd.isna(sp_val) else float(sp_val)
                        if cnt > 0 and sp is not None:
                            numerator += cnt * sp

                    vavg = None if (suma == 0 or numerator == 0) else round(numerator / suma)

                    vozilo_id = vozilo_map.get(razred)
                    if vozilo_id is None:
                        continue

                    rows_to_insert.append({
                        "datum_id": int(row["datum_id"]),
                        "brojac_id": int(brojac_id),
                        "vozilo_id": int(vozilo_id),
                        "suma": int(suma),
                        "vavg": vavg
                    })

            if rows_to_insert:
                with engine.begin() as conn:
                    conn.execute(
                        text(
                            "INSERT IGNORE INTO fact_saobracaj (datum_id, brojac_id, vozilo_id, suma, vavg) "
                            "VALUES (:datum_id, :brojac_id, :vozilo_id, :suma, :vavg)"
                        ),
                        rows_to_insert
                    )

            total_inserted += len(rows_to_insert)


print(f"fact tabela popunjena")