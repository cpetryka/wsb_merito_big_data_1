import requests
import pandas as pd
import sqlite3
import matplotlib
import matplotlib.pyplot as plt
matplotlib.use("Agg")

# ----------------------------------------------------------------------
# 1 — Get data (API ----> DataFrame)
# ----------------------------------------------------------------------

# Pobranie danych o wszystkich krajach z API REST Countries
url = "https://restcountries.com/v3.1/all?fields=name,capital,region,subregion,population,area,currencies"
response = requests.get(url, timeout=20)
response.raise_for_status()  # if status != 200, raise an exception
data = response.json()


def get_currency(currencies_dict):
    if currencies_dict:
        return list(currencies_dict.keys())[0]
    return None


# Get data from JSON (only those required for part 1)
nazwy = [kraj.get("name", {}).get("common", None) for kraj in data]
stolice = [kraj.get("capital", [None])[0] if kraj.get("capital") else None for kraj in data]
regiony = [kraj.get("region", None) for kraj in data]
subregiony = [kraj.get("subregion", None) for kraj in data]
populacje = [kraj.get("population", None) for kraj in data]
powierzchnie = [kraj.get("area", None) for kraj in data]
waluty = [get_currency(kraj.get("currencies", None)) for kraj in data]


# Create a DataFrame
df = pd.DataFrame({
    "nazwa": nazwy,
    "stolica": stolice,
    "region": regiony,
    "subregion": subregiony,
    "populacja": populacje,
    "powierzchnia": powierzchnie,
    "waluta": waluty
})
# Show the head, shape and dtypes of the DataFrame
print("\n--- head() ---")
print(df.head())

print(f"\n--- shape ---")
print(f"Rozmiar: {df.shape[0]} wierszy × {df.shape[1]} kolumn")

print("\n--- dtypes ---")
print(df.dtypes)


# ---------------------------------------------------------------------
# 2 - Save data to SQLite database
# ----------------------------------------------------------------------
conn = sqlite3.connect("kraje_swiata.db")

df.to_sql("kraje", conn, if_exists="replace", index=False)
print("\nZapisano DataFrame do tabeli 'kraje'")

# ----------------------------------------------------------------------
# 3 -SQL analysis
# ---------------------------------------------------------------------

# 1
print("\n" + "=" * 60)
print("1. Łączna populacja świata")
print("=" * 60)

df_populacja = pd.read_sql_query("""
    SELECT SUM(populacja) AS laczna_populacja
    FROM kraje
""", conn)
print(df_populacja)

# 2
print("\n" + "=" * 60)
print("2. Top 10 krajów wg populacji")
print("=" * 60)

df_top10 = pd.read_sql_query("""
    SELECT nazwa, populacja
    FROM kraje
    ORDER BY populacja DESC
    LIMIT 10
""", conn)
print(df_top10)

# 3
print("\n" + "=" * 60)
print("3. Liczba krajów i średnia populacja wg regionu")
print("=" * 60)

df_regiony = pd.read_sql_query("""
    SELECT
        region,
        COUNT(*) AS liczba_krajow,
        ROUND(AVG(populacja), 0) AS srednia_populacja
    FROM kraje
    WHERE region IS NOT NULL AND region != ''
    GROUP BY region
    ORDER BY liczba_krajow DESC
""", conn)
print(df_regiony)

# 4
print("\n" + "=" * 60)
print("4. Kraje z powierzchnią większą niż Polska (312 679 km²)")
print("=" * 60)

df_wieksze = pd.read_sql_query("""
    SELECT nazwa, powierzchnia
    FROM kraje
    WHERE powierzchnia > 312679
    ORDER BY powierzchnia DESC
""", conn)
print(df_wieksze)

# 5
print("\n" + "=" * 60)
print("5. Kraj z najwyższą gęstością zaludnienia")
print("=" * 60)

df_gestosc = pd.read_sql_query("""
    SELECT
        nazwa,
        populacja,
        powierzchnia,
        ROUND(CAST(populacja AS REAL) / powierzchnia, 2) AS gestosc_zaludnienia
    FROM kraje
    WHERE powierzchnia > 0
    ORDER BY gestosc_zaludnienia DESC
    LIMIT 1
""", conn)
print(df_gestosc)


# ----------------------------------------------------------------------
# 4 - Visualization
# ----------------------------------------------------------------------

df_wykres = pd.read_sql_query("""
    SELECT
        region,
        SUM(populacja) AS laczna_populacja
    FROM kraje
    WHERE region IS NOT NULL AND region != ''
    GROUP BY region
    ORDER BY laczna_populacja DESC
""", conn)

plt.figure(figsize=(12, 6))
plt.bar(df_wykres["region"], df_wykres["laczna_populacja"], color="steelblue")
plt.title("Łączna populacja każdego regionu świata", fontsize=14)
plt.xlabel("Region", fontsize=12)
plt.ylabel("Populacja", fontsize=12)
plt.xticks(rotation=30, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("populacja_regionow.png", dpi=150)


# Close connection to the database
conn.close()
print("\nPołączenie z bazą zamknięte.")
