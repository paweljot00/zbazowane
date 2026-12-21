magazyn_py_code = """import pandas as pd
import random

def generuj_towary(seed=42):
    \"\"\"
    Generuje początkową ramkę danych z towarami przy użyciu określonego ziarna losowości.
    Zapewnia to powtarzalność danych przy każdym uruchomieniu.
    \"\"\"
    # Dobrane 7 przykładowych towarów nawiązujących do Twojego notatnika
    asortyment = [
        "matcha latte", 
        "matcha cherry", 
        "hojitcha", 
        "czarna herbata", 
        "matcha podlaska", 
        "myszka bezprzewodowa",
        "klawiatura mechaniczna"
    ]
    
    # Inicjalizacja losowości ze stałym seedem
    rng = random.Random(seed)
    
    dane = []
    for towar in asortyment:
        # Losowa liczba początkowa sztuk od 5 do 50
        liczba = rng.randint(5, 50)
        dane.append({"nazwa": towar, "liczba": int(liczba)})
        
    return pd.DataFrame(dane)

def przyjecie(df, nazwa, n):
    \"\"\"
    Przyjmuje towar do magazynu. Zwiększa ilość istniejącego produktu
    lub dopisuje nowy produkt na końcu ramki danych za pomocą pd.concat().
    Zwraca nową kopię DataFrame.
    \"\"\"
    if n <= 0:
        raise ValueError("Ilość przyjmowanego towaru musi być większa od zera.")
        
    # Kopia ramki danych, aby nie mutować oryginału bezpośrednio
    nowe_df = df.copy()
    nazwa_znormalizowana = nazwa.strip().lower()
    
    # Sprawdzamy, czy towar już istnieje (ignorując wielkość liter)
    maska = nowe_df["nazwa"].str.lower() == nazwa_znormalizowana
    
    if maska.any():
        # Jeżeli istnieje, zwiększamy jego ilość
        indeks = nowe_df[maska].index[0]
        nowa_wartosc = nowe_df.at[indeks, "liczba"] + n
        nowe_df.loc[indeks, "liczba"] = int(nowa_wartosc)
    else:
        # Jeżeli nie istnieje, tworzymy nowy wiersz i dołączamy za pomocą pd.concat
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa.strip(), "liczba": int(n)}])
        nowe_df = pd.concat([nowe_df, nowy_wiersz], ignore_index=True)
        
    return nowe_df

def wydanie(df, nazwa, n):
    \"\"\"
    Wydaje towar z magazynu. Zmniejsza jego ilość o podaną wartość.
    Zgłasza ValueError, jeżeli towaru nie ma lub brak jest wystarczającej ilości.
    Zwraca nową kopię DataFrame.
    \"\"\"
    if n <= 0:
        raise ValueError("Ilość wydawanego towaru musi być większa od zera.")
        
    nowe_df = df.copy()
    nazwa_znormalizowana = nazwa.strip().lower()
    
    maska = nowe_df["nazwa"].str.lower() == nazwa_znormalizowana
    
    if not maska.any():
        raise ValueError(f"Brak towaru \"{nazwa}\" w magazynie.")
        
    indeks = nowe_df[maska].index[0]
    stan_obecny = nowe_df.at[indeks, "liczba"]
    
    if stan_obecny < n:
        raise ValueError(f"Niewystarczająca ilość towaru. Chcesz wydać {n} szt., a w magazynie jest tylko {stan_obecny} szt.")
        
    # Aktualizacja stanu bez usuwania towaru o ilości 0
    nowy_stan = stan_obecny - n
    nowe_df.loc[indeks, "liczba"] = int(nowy_stan)
    
    return nowe_df

def pobierz_podsumowanie_magazynu(df):
    \"\"\"
    [Funkcja z tabeli - dodatkowa]:
    Oblicza sumaryczne wskaźniki magazynowe.
    \"\"\"
    total_sztuk = int(df["liczba"].sum())
    unikalne_pozycje = int(df["nazwa"].nunique())
    brak_na_stanie = int((df["liczba"] == 0).sum())
    return {
        "suma_towarow": total_sztuk,
        "unikalne_pozycje": unikalne_pozycje,
        "brak_na_stanie": brak_na_stanie
    }
\"\""

with open('magazyn.py', 'w', encoding='utf-8') as f:
    f.write(magazyn_py_code)

print("Zapisano plik magazyn.py!")
