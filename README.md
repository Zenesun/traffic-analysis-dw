# Traffic Analysis — Data Warehouse & FIM

Analiza saobraćajnih podataka Crne Gore zasnovana na Data Warehouse sistemu i Frequent Itemset Mining analizi.

## O projektu

Projekat se sastoji od dva dijela:

**Dio I — Data Warehouse** — projektovanje i implementacija skladišta podataka korišćenjem javno dostupnih podataka sa brojača saobraćaja ([data.gov.me](https://data.gov.me/organization/uprava-za-saobracaj?q=brojaci)). Podaci pokrivaju 9 brojača raspoređenih u tri regije (centar, primorje, sjever) za 2024. i 2025. godinu.

**Dio II — Frequent Itemset Mining** — primjena Apriori algoritma na base kuboid Data Warehouse sistema radi otkrivanja obrazaca u saobraćaju (nivo saobraćaja, tempo vožnje, dani u sedmici, kvartali, regije).

## Tehnologije

- Python, pandas, SQLAlchemy, mlxtend
- MySQL
- Tableau

## Struktura

```
traffic-analysis-dw/
├── data/
│   ├── 2024/
│   │   ├── centar/
│   │   ├── primorje/
│   │   └── sjever/
│   └── 2025/
│       ├── centar/
│       ├── primorje/
│       └── sjever/
├── warehouse/
│   ├── schema.sql         # kreiranje baze i tabela
│   ├── etl.py             # ETL proces
│   └── erdijagram.mwb     # ER dijagram
├── analysis/
│   ├── apriori.py         # FIM analiza sa Apriori algoritmom
│   └── interactive_search.py  # interaktivna pretraga itemsetova i pravila
├── docs/
│   ├── dw_dokumentacija.pdf
│   ├── fim_izvjestaj.pdf
│   └── traffic_analysis_dashboard.twb
└── requirements.txt
```

## Pokretanje

1. Kreiranje baze podataka i tabela:
```bash
mysql -u root -p < warehouse/schema.sql
```

2. Instalacija zavisnosti i pokretanje ETL-a:
```bash
pip install -r requirements.txt
python warehouse/etl.py
```

3. Pokretanje FIM analize:
```bash
python analysis/apriori.py
```

4. Pretraživanje rezultata:
```bash
python analysis/interactive_search.py
```

## Podaci

Star schema model sa tri dimenzije i jednom fakt tabelom:

- `dim_vrijeme` — vremenska dimenzija (dan → mjesec → kvartal → godina)
- `dim_brojac` — geografska dimenzija sa SCD2 (brojač → opština → regija)
- `dim_vozilo` — dimenzija vozila (razred → tip)
- `fact_saobracaj` — broj vozila i prosječna brzina po danu, brojaču i razredu vozila
