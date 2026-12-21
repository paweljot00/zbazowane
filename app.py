import streamlit as st
import pandas as pd
import magazyn

# Ustawienia strony
st.set_page_config(page_title="Nowoczesny Magazyn Logistyczny", page_icon="📦", layout="centered")

# --- Ustawienia motywów wizualnych ---
MOTYWY = {
    "Forest Matcha 🌿": {"primary": "#2E7D32", "bg_header": "#E8F5E9", "emoji": "🌿"},
    "Midnight Tech 💻": {"primary": "#1E88E5", "bg_header": "#E3F2FD", "emoji": "💻"},
    "Cherry Delight 🍒": {"primary": "#C2185B", "bg_header": "#FCE4EC", "emoji": "🍒"},
    "Warm Logistics 🪵": {"primary": "#E65100", "bg_header": "#FFF3E0", "emoji": "🪵"}
}

# Panel boczny - personalizacja i motywy
st.sidebar.header("🎨 Wybór Motywu")
wybrany_motyw = st.sidebar.selectbox("Wybierz styl aplikacji:", list(MOTYWY.keys()))
styl = MOTYWY[wybrany_motyw]

st.sidebar.markdown("--- ")
st.sidebar.header("⚙️ Parametry Logistyczne")
prog_ostrzezenia = st.sidebar.slider("Próg niskiego zapasu (szt.):", min_value=2, max_value=20, value=8, step=1)

# Nagłówek aplikacji z dopasowanym tłem motywu
st.markdown(
    f"<div style=\"background-color: {styl['bg_header']}; padding: 20px; border-radius: 10px; border-left: 8px solid {styl['primary']};\">"
    f"<h1 style=\"color: #111111; margin: 0;\">{styl['emoji']} System Magazynowy</h1>"
    f"<p style=\"color: #555555; margin: 5px 0 0 0; font-size: 1.1em;\">Wersja ulepszona z motywami i zarządzaniem progowym zapasów</p>"
    f"</div>", 
    unsafe_allow_html=True
)

# Inicjalizacja stanu sesji (wykonywana tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Sekcja operacji
st.write("")
st.subheader("📥 Rejestracja Ruchu Towarów")
with st.form(key="operacja_magazynowa"):
    nazwa_towaru = st.text_input("Nazwa towaru:", placeholder="np. matcha latte")
    ilosc_sztuk = st.number_input("Ilość (sztuki):", min_value=1, value=1, step=1)
    typ_operacji = st.selectbox("Wybierz typ operacji:", ["Przyjęcie towaru", "Wydanie towaru"])

    potwierdz = st.form_submit_button(label="Zatwierdź i Wykonaj")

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

# --- Wyszukiwanie, Filtrowanie i Sortowanie ---
st.subheader("📊 Stan Zapasu i Filtry")

col_szukaj, col_filtr, col_sort = st.columns(3)

with col_szukaj:
    szukana_fraza = st.text_input("🔍 Wyszukaj produkt:", "")
with col_filtr:
    filtr_stanu = st.selectbox(
        "Filter dostępności:", 
        ["Wszystkie", "Dostępne (>0)", "Do pilnego zamówienia (0)", f"Mało zapasów (< {prog_ostrzezenia})"]
    )
with col_sort:
    opcja_sortowania = st.selectbox(
        "Sortowanie:", 
        ["Domyślne", "Nazwa (A-Z)", "Stan (rosnąco)", "Stan (malejąco)"]
    )

# Kopia robocza danych do filtrów
df_wyswietl = st.session_state["towary"].copy()

# Zastosowanie wyszukiwania tekstowego
if szukana_fraza:
    df_wyswietl = df_wyswietl[df_wyswietl["nazwa"].str.contains(szukana_fraza, case=False)]

# Zastosowanie filtrów statusu zapasu
if filtr_stanu == "Dostępne (>0)":
    df_wyswietl = df_wyswietl[df_wyswietl["liczba"] > 0]
elif filtr_stanu == "Do pilnego zamówienia (0)":
    df_wyswietl = df_wyswietl[df_wyswietl["liczba"] == 0]
elif filtr_stanu == f"Mało zapasów (< {prog_ostrzezenia})":
    df_wyswietl = df_wyswietl[(df_wyswietl["liczba"] < prog_ostrzezenia) & (df_wyswietl["liczba"] > 0)]

# Zastosowanie sortowania
if opcja_sortowania == "Nazwa (A-Z)":
    df_wyswietl = df_wyswietl.sort_values(by="nazwa", ascending=True)
elif opcja_sortowania == "Stan (rosnąco)":
    df_wyswietl = df_wyswietl.sort_values(by="liczba", ascending=True)
elif opcja_sortowania == "Stan (malejąco)":
    df_wyswietl = df_wyswietl.sort_values(by="liczba", ascending=False)

# Wyświetlenie tabeli asortymentu
st.dataframe(df_wyswietl, use_container_width=True)

# --- Statystyki KPI Magazynu ---
statystyki = magazyn.pobierz_podsumowanie_magazynu(st.session_state["towary"], prog_ostrzezenia)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Suma zapasów", statystyki["suma_towarow"])
with col2:
    st.metric("Unikalne SKU", statystyki["unikalne_pozycje"])
with col3:
    st.metric("Puste stany (0)", statystyki["brak_na_stanie"])
with col4:
    st.metric(f"Niskie stany (< {prog_ostrzezenia})", statystyki["niski_stan"])

# --- Dopasowany wykres wizualny ---
if not st.session_state["towary"].empty:
    st.write("")
    st.subheader("📈 Wizualizacja Poziomów Zapasów")
    chart_df = st.session_state["towary"].set_index("nazwa")
    # Wykres przyjmuje wiodący kolor z wybranego motywu
    st.bar_chart(chart_df["liczba"], color=styl["primary"])
