import streamlit as st
import pandas as pd
import magazyn

# Ustawienia strony
st.set_page_config(page_title="Nowoczesny Magazyn Logistyczny", page_icon="📦", layout="centered")

# --- Konfiguracja Pełnych Motywów Strony (CSS) ---
MOTYWY = {
    "Forest Matcha 🌿": {
        "primary": "#2E7D32",
        "bg_app": "#F1F8E9",
        "bg_card": "#FFFFFF",
        "text_main": "#1B5E20",
        "text_muted": "#4E342E",
        "border_color": "#C5E1A5",
        "btn_bg": "#2E7D32",
        "btn_text": "#FFFFFF",
        "emoji": "🌿"
    },
    "Midnight Tech 💻": {
        "primary": "#00E5FF",
        "bg_app": "#0A192F",
        "bg_card": "#172A45",
        "text_main": "#F4F9FF",
        "text_muted": "#8892B0",
        "border_color": "#303C55",
        "btn_bg": "#00E5FF",
        "btn_text": "#0A192F",
        "emoji": "💻"
    },
    "Cherry Delight 🍒": {
        "primary": "#C2185B",
        "bg_app": "#FFF0F5",
        "bg_card": "#FFFFFF",
        "text_main": "#880E4F",
        "text_muted": "#4A148C",
        "border_color": "#F8BBD0",
        "btn_bg": "#C2185B",
        "btn_text": "#FFFFFF",
        "emoji": "🍒"
    },
    "Warm Logistics 🪵": {
        "primary": "#FF6F00",
        "bg_app": "#FFF8E1",
        "bg_card": "#FFFFFF",
        "text_main": "#5D4037",
        "text_muted": "#3E2723",
        "border_color": "#FFE082",
        "btn_bg": "#FF6F00",
        "btn_text": "#FFFFFF",
        "emoji": "🪵"
    }
}

# Panel boczny - konfiguracja
st.sidebar.header("🎨 Motyw i Styl")
wybrany_motyw = st.sidebar.selectbox("Wybierz styl całej strony:", list(MOTYWY.keys()))
styl = MOTYWY[wybrany_motyw]

st.sidebar.markdown("--- ")
st.sidebar.header("⚙️ Parametry Magazynu")
prog_ostrzezenia = st.sidebar.slider("Próg niskiego zapasu (szt.):", min_value=2, max_value=20, value=8, step=1)

# --- Wstrzykiwanie dynamicznego stylu CSS na całą stronę ---
css_modyfikacja = f"""
<style>
    /* Tło całej aplikacji */
    .stApp {{
        background-color: {styl['bg_app']} !important;
    }}
    
    /* Kolory nagłówków i zwykłych tekstów */
    h1, h2, h3, p, span, label, .stMarkdown {{
        color: {styl['text_main']} !important;
    }}
    
    /* Stylizacja kontenerów, kart oraz formularzy */
    div[data-testid="stForm"], .stDataFrame, div[data-testid="metric-container"] {{
        background-color: {styl['bg_card']} !important;
        border: 2px solid {styl['border_color']} !important;
        border-radius: 12px !important;
        padding: 20px !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05) !important;
    }}
    
    /* Dostosowanie przycisków formularza */
    button[kind="primaryFormSubmit"] {{
        background-color: {styl['btn_bg']} !important;
        color: {styl['btn_text']} !important;
        border: none !important;
        font-weight: bold !important;
        border-radius: 8px !important;
        transition: transform 0.2s !important;
    }}
    
    button[kind="primaryFormSubmit"]:hover {{
        transform: scale(1.02) !important;
    }}
</style>
"""
st.markdown(css_modyfikacja, unsafe_allow_html=True)

# Nagłówek wizualny
st.markdown(
    f"<div style='background-color: {styl['bg_card']}; padding: 20px; border-radius: 12px; border: 2px solid {styl['border_color']}; border-left: 8px solid {styl['primary']};'>"
    f"<h1 style='color: {styl['text_main']}; margin:0;'>{styl['emoji']} Nowoczesny System Magazynowy</h1>"
    f"<p style='color: {styl['text_muted']}; margin: 5px 0 0 0; font-size: 1.1em;'>Całkowicie spersonalizowany widok logistyczny</p>"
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
    st.bar_chart(chart_df["liczba"], color=styl["primary"])
