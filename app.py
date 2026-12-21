import streamlit as st
import pandas as pd
import magazyn

# Ustawienia strony
st.set_page_config(page_title="Zaawansowany System Magazynowy", page_icon="📦", layout="centered")

st.title("📦 Zaawansowany System Zarządzania Magazynem")
st.write("Ulepszona wersja aplikacji logistycznej z wizualizacją danych i ostrzeżeniami")

# Inicjalizacja stanu sesji (wykonywana tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Formularz operacji magazynowych
st.subheader("📥 Nowa operacja")
with st.form(key="operacja_magazynowa"):
    nazwa_towaru = st.text_input("Nazwa towaru:", placeholder="np. matcha latte")
    ilosc_sztuk = st.number_input("Ilość (sztuki):", min_value=1, value=1, step=1)
    typ_operacji = st.selectbox("Wybierz typ operacji:", ["Przyjęcie towaru", "Wydanie towaru"])

    potwierdz = st.form_submit_button(label="Wykonaj operację")

# Obsługa zgłoszenia formularza
if potwierdz:
    if not nazwa_towaru.strip():
        st.error("Wpisz nazwę towaru!")
    else:
        try:
            if typ_operacji == "Przyjęcie towaru":
                st.session_state["towary"] = magazyn.przyjecie(
                    st.session_state["towary"],
                    nazwa_towaru,
                    ilosc_sztuk
                )
                st.success(f"Pomyślnie przyjęto {ilosc_sztuk} szt. towaru: \"{nazwa_towaru}\"")
            elif typ_operacji == "Wydanie towaru":
                st.session_state["towary"] = magazyn.wydanie(
                    st.session_state["towary"],
                    nazwa_towaru,
                    ilosc_sztuk
                )
                st.success(f"Pomyślnie wydano {ilosc_sztuk} szt. towaru: \"{nazwa_towaru}\"")
        except ValueError as e:
            st.error(f"Błąd operacji: {e}")

# --- Wyszukiwanie i filtrowanie stanów ---
st.subheader("🔍 Filtrowanie i wyszukiwanie zapasów")
col_szukaj, col_filtr = st.columns(2)

with col_szukaj:
    szukana_fraza = st.text_input("Filtruj po nazwie:", "")
with col_filtr:
    filtr_stanu = st.selectbox(
        "Pokaż towary:", 
        ["Wszystkie", "Tylko dostępne (>0)", "Do zamówienia (stan 0)", "Kończące się (< 5)"]
    )

# Kopia do bezpiecznego wyświetlania
df_wyswietl = st.session_state["towary"].copy()

# Filtrowanie tekstowe
if szukana_fraza:
    df_wyswietl = df_wyswietl[df_wyswietl["nazwa"].str.contains(szukana_fraza, case=False)]

# Filtrowanie po stanie magazynowym
if filtr_stanu == "Tylko dostępne (>0)":
    df_wyswietl = df_wyswietl[df_wyswietl["liczba"] > 0]
elif filtr_stanu == "Do zamówienia (stan 0)":
    df_wyswietl = df_wyswietl[df_wyswietl["liczba"] == 0]
elif filtr_stanu == "Kończące się (< 5)":
    df_wyswietl = df_wyswietl[(df_wyswietl["liczba"] < 5) & (df_wyswietl["liczba"] > 0)]

# Wyświetlenie tabeli z danymi
st.dataframe(df_wyswietl, use_container_width=True)

# --- Statystyki i Wskaźniki ---
st.subheader("📊 Wskaźniki KPI Magazynu")
statystyki = magazyn.pobierz_podsumowanie_magazynu(st.session_state["towary"])

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Wszystkich sztuk", statystyki["suma_towarow"])
with col2:
    st.metric("Unikalne pozycje", statystyki["unikalne_pozycje"])
with col3:
    st.metric("Brak na stanie (0)", statystyki["brak_na_stanie"])
with col4:
    # Nowy licznik niskich stanów ostrzegawczych
    st.metric("Niski stan (1-4 szt.)", statystyki["niski_stan"])

# --- Wykres stanu magazynowego ---
if not st.session_state["towary"].empty:
    st.subheader("📈 Wykres poziomu zapasów")
    # Przygotowanie danych do prostego natywnego wykresu Streamlit
    chart_data = st.session_state["towary"].set_index("nazwa")
    st.bar_chart(chart_data["liczba"])
