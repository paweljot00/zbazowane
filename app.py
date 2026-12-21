import streamlit as st
import pandas as pd
import random
import magazyn

# 1. USTAWIENIA STRONY
st.set_page_config(page_title="System Zarządzania Magazynem", page_icon="📦", layout="centered")

# Inicjalizacja stanu sesji (wykonywana tylko raz)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# 2. PANEL BOCZNY (USTAWIENIA I DESIGN)
st.sidebar.header("🎨 Styl i Personalizacja")
motyw = st.sidebar.selectbox(
    "Wybierz motyw wizualny:",
    ["Midnight Tech", "Classic Forest", "Sakura Blossom", "Light Sand"]
)

# Definicje stylów CSS z pełnym kontrastem i widocznością napisów we wszystkich motywach
if motyw == "Midnight Tech":
    bg_color = "#0d1117"
    text_color = "#f0f6fc"
    sidebar_bg = "#161b22"
    accent_color = "#58a6ff"
    card_bg = "#21262d"
    css_styles = f'"""
    <style>
    .stApp {{ background-color: {bg_color}; color: {text_color}; }}
    [data-testid="stSidebar"] {{ background-color: {sidebar_bg}; }}
    h1, h2, h3, h4, h5, h6, p, label, .stMarkdown, span, div {{ color: {text_color} !important; }}
    div[data-testid="stMetricValue"] {{ color: {accent_color} !important; }}
    .stButton>button {{ background-color: {accent_color} !important; color: #ffffff !important; border-radius: 8px; }}
    div[data-testid="stForm"] {{ background-color: {card_bg}; border: 1px solid #30363d; border-radius: 10px; padding: 20px; }}
    </style>
    """'
elif motyw == "Classic Forest":
    bg_color = "#1b2e24"
    text_color = "#f4f9f4"
    sidebar_bg = "#122018"
    accent_color = "#e3b85a"
    card_bg = "#243d30"
    css_styles = f'"""
    <style>
    .stApp {{ background-color: {bg_color}; color: {text_color}; }}
    [data-testid="stSidebar"] {{ background-color: {sidebar_bg}; }}
    h1, h2, h3, h4, h5, h6, p, label, .stMarkdown, span, div {{ color: {text_color} !important; }}
    div[data-testid="stMetricValue"] {{ color: {accent_color} !important; }}
    .stButton>button {{ background-color: {accent_color} !important; color: #122018 !important; font-weight: bold; border-radius: 8px; }}
    div[data-testid="stForm"] {{ background-color: {card_bg}; border: 1px solid #2d4f3e; border-radius: 10px; padding: 20px; }}
    </style>
    """'
elif motyw == "Sakura Blossom":
    bg_color = "#fff5f5"
    text_color = "#4a1525"
    sidebar_bg = "#ffd3dc"
    accent_color = "#ff85a2"
    card_bg = "#ffe3e8"
    css_styles = f'"""
    <style>
    .stApp {{ background-color: {bg_color}; color: {text_color}; }}
    [data-testid="stSidebar"] {{ background-color: {sidebar_bg}; }}
    h1, h2, h3, h4, h5, h6, p, label, .stMarkdown, span, div {{ color: {text_color} !important; }}
    div[data-testid="stMetricValue"] {{ color: {accent_color} !important; }}
    .stButton>button {{ background-color: {accent_color} !important; color: white !important; border-radius: 8px; }}
    div[data-testid="stForm"] {{ background-color: {card_bg}; border: 1px solid #ffccd5; border-radius: 10px; padding: 20px; }}
    </style>
    """'
else: # Light Sand
    bg_color = "#fdfbf7"
    text_color = "#3e2723"
    sidebar_bg = "#efebe9"
    accent_color = "#8d6e63"
    card_bg = "#f5f5f5"
    css_styles = f'"""
    <style>
    .stApp {{ background-color: {bg_color}; color: {text_color}; }}
    [data-testid="stSidebar"] {{ background-color: {sidebar_bg}; }}
    h1, h2, h3, h4, h5, h6, p, label, .stMarkdown, span, div {{ color: {text_color} !important; }}
    div[data-testid="stMetricValue"] {{ color: {accent_color} !important; }}
    .stButton>button {{ background-color: {accent_color} !important; color: white !important; border-radius: 8px; }}
    div[data-testid="stForm"] {{ background-color: {card_bg}; border: 1px solid #d7ccc8; border-radius: 10px; padding: 20px; }}
    </style>
    """'

# Wstrzyknięcie ostylowania
st.markdown(css_styles, unsafe_allow_html=True)

# 3. INTERFEJS GŁÓWNY
st.title("📦 System Zarządzania Magazynem")
st.write("Wygodny, interaktywny asystent logistyczny studenta z płynnym dostosowaniem motywów.")

# Szybkie akcje w panelu bocznym
st.sidebar.markdown("---")
st.sidebar.subheader("⚡ Szybkie akcje")
if st.sidebar.button("🎲 Symuluj dostawę (losowe ilości)"):
    for index, row in st.session_state["towary"].iterrows():
        st.session_state["towary"].at[index, "liczba"] += random.randint(1, 15)
    st.sidebar.success("Zwiększono stan produktów!")

if st.sidebar.button("🔄 Resetuj magazyn do domyślnych"):
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)
    st.sidebar.info("Przywrócono stan początkowy.")

# 4. FORMULARZ OPERACJI
st.subheader("📥 Nowa operacja magazynowa")
with st.form(key="operacja_magazynowa"):
    nazwa_towaru = st.text_input("Nazwa towaru:", placeholder="np. matcha latte")
    ilosc_sztuk = st.number_input("Ilość (sztuki):", min_value=1, value=1, step=1)
    typ_operacji = st.selectbox("Wybierz typ operacji:", ["Przyjęcie towaru", "Wydanie towaru"])
    potwierdz = st.form_submit_button(label="Zatwierdź i wykonaj")

# Obsługa dodawania/wydawania
if potwierdz:
    if not nazwa_towaru.strip():
        st.error("Błąd: Nazwa towaru nie może być pusta!")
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

# 5. AKTUALNY STAN MAGAZYNU I STATYSTYKI
st.subheader("📊 Widok magazynu")

wyszukiwarka = st.text_input("🔍 Szybkie filtrowanie tabeli (wpisz nazwę):", "")
if wyszukiwarka:
    tabela_do_pokazania = st.session_state["towary"][st.session_state["towary"]["nazwa"].str.lower().str.contains(wyszukiwarka.lower())]
else:
    tabela_do_pokazania = st.session_state["towary"]

st.dataframe(tabela_do_pokazania, use_container_width=True)

# Statystyki z podsumowaniem
statystyki = magazyn.pobierz_podsumowanie_magazynu(st.session_state["towary"])

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Suma wszystkich sztuk 📦", statystyki["suma_towarow"])
with col2:
    st.metric("Unikalne pozycje 🏷️", statystyki["unikalne_pozycje"])
with col3:
    st.metric("Puste stany (0 szt.) ⚠️", statystyki["brak_na_stanie"])
