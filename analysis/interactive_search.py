import pandas as pd


pd.set_option('display.max_colwidth', None)
pd.set_option('display.width', 200)


def search_itemsets(itemsets_df, keywords):
    keywords = [k.strip() for k in keywords.split(",")]

    if not keywords:
        return itemsets_df.copy()

    def match(itemset_str):
        items = [i.strip().lower() for i in itemset_str.split(",")]
        return all(any(k.lower() == item for item in items) for k in keywords)

    return itemsets_df[itemsets_df["itemsets"].apply(match)].copy()


def sort_itemsets(df, by, asc):
    return df.sort_values(by=by, ascending=asc)


def print_table(df):
    if df.empty:
        print("\nNema rezultata koji odgovaraju trazenim kriterijumima.")
        return
    df_to_print = df.copy()
    df_to_print.index = range(1, len(df_to_print) + 1)
    print(df_to_print)


def search_rules(rules_df, antecedents_input, consequents_input):
    if antecedents_input.strip() == "#":
        antecedent_keywords = []
    else:
        antecedent_keywords = [k.strip().lower() for k in antecedents_input.split(",")]

    if consequents_input.strip() == "#":
        consequent_keywords = []
    else:
        consequent_keywords = [k.strip().lower() for k in consequents_input.split(",")]

    def antecedents_match(row):
        items = [i.strip().lower() for i in row["antecedents"]]
        return all(any(k == item for item in items) for k in antecedent_keywords)

    def consequents_match(row):
        items = [i.strip().lower() for i in row["consequents"]]
        return all(any(k == item for item in items) for k in consequent_keywords)

    filtered = rules_df[
        rules_df.apply(antecedents_match, axis=1) &
        rules_df.apply(consequents_match, axis=1)
    ].copy()

    return filtered



min_support_values = [0.02, 0.05, 0.10, 0.15, 0.20]

itemset_results = {}
rules_results = {}
for min_sup in min_support_values:
    itemset_results[min_sup] = pd.read_csv(f"0_{int(min_sup*100):02d}.csv")
    rules_df = pd.read_csv(f"rules_0_{int(min_sup*100):02d}.csv")
    rules_df["antecedents"] = rules_df["antecedents"].str.split(", ").apply(lambda x: [i.strip() for i in x])
    rules_df["consequents"] = rules_df["consequents"].str.split(", ").apply(lambda x: [i.strip() for i in x])
    rules_results[min_sup] = rules_df

current_min_sup = None


while True:
    if current_min_sup is None:
        ms = input("\nUnesite support (0.02 / 0.05 / 0.10 / 0.15 / 0.20) ili 0 za izlaz: ").strip()
        if ms == "0":
            break
        try:
            ms = float(ms)
        except:
            print("\nNevazeci unos. Unesite ponovo")
            continue
        if ms not in itemset_results:
            print("\nNepostojeci support. Unesite ponovo")
            continue
        current_min_sup = ms
        data_itemset = itemset_results[current_min_sup]
        data_rules = rules_results[current_min_sup]
        continue

    print(f"\nTrenutni support = {current_min_sup}")
    print("1 - Pretraga itemsetova")
    print("2 - Sortiranje itemsetova po support-u")
    print("3 - Sortiranje itemsetova po duzini")
    print("4 - Pretraga asocijativnih pravila")
    print("5 - Promjena supporta")
    print("0 - Izlaz")

    c = input("Opcija: ").strip()

    if c == "1":
        k = input("\nUnesite item (moze vise, odvojeno zarezom): ").strip()
        print_table(search_itemsets(data_itemset, k).head(20))

    elif c == "2":
        print("\n1 - Opadajuce")
        print("2 - Rastuce")
        asc = input("Izbor: ").strip() == "2"
        print_table(sort_itemsets(data_itemset, "support", asc).head(20))

    elif c == "3":
        print("\n1 - Opadajuce")
        print("2 - Rastuce")
        asc = input("Izbor: ").strip() == "2"
        print_table(sort_itemsets(data_itemset, "length", asc).head(20))

    elif c == "4":
        print("\nUnesite antecedens (odvojeno zarezom, # ako ne zelite nista):")
        ant_k = input("Antecedens: ").strip()
        print("Unesite konsekvens (# ako ne zelite nista):")
        cons_k = input("Konsekvens: ").strip()
        filtered_rules = search_rules(data_rules, ant_k, cons_k)
        if filtered_rules.empty:
            print("\nNema pravila koja odgovaraju trazenim kriterijumima.")
        else:
            to_show = filtered_rules.copy()
            to_show["antecedents"] = to_show["antecedents"].apply(lambda x: ", ".join(x))
            to_show["consequents"] = to_show["consequents"].apply(lambda x: ", ".join(x))
            print_table(to_show[["antecedents", "consequents", "support", "confidence"]].head(20))

    elif c == "5":
        current_min_sup = None

    elif c == "0":
        break

    else:
        print("\nNevazeca opcija. Unestite ponovo")