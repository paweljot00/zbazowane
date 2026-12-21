import streamlit as st
import pandas as pd
import magazyn

# Ustawienia strony
st.set_page_config(page_title="System Zarządzania Magazynem", page_icon="📦", layout="centered")

st.title("📦 System Zarządzania Magazynem")
st.write("Projekt zaliczeniowy z podstaw programowania – student logistyki")

# Inicjalizacja stanu sesji (wykonywana tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Formularz operacji magazynowych
st.subheader("📥 Formularz operacji")
with st.form(key="operacja_magazynowa"):
    nazwa_towaru = st.text_input("Nazwa towaru:", placeholder="np. matcha latte")
    ilosc_sztuk = st.number_input("Ilość (sztuki):", min_value=1, value=1, step=1)
    typ_operacji = st.selectbox("Wybierz typ operacji:", ["Przyjęcie towaru", "Wydanie towaru"])

    potwierdz = st.form_submit_button(label="Wykonaj")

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

# Wyświetlanie aktualnego stanu i statystyk
st.subheader("📊 Aktualny stan magazynowy")

# Wyświetlenie tabeli z danymi
st.dataframe(st.session_state["towary"], use_container_width=True)

# Wywołanie dodatkowej funkcji podsumowującej stan magazynowy
statystyki = magazyn.pobierz_podsumowanie_magazynu(st.session_state["towary"])

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Wszystkich sztuk razem", statystyki["suma_towarow"])
with col2:
    st.metric("Unikalne pozycje", statystyki["unikalne_pozycje"])
with col3:
    st.metric("Pozycje z zerowym stanem", statystyki["brak_na_stanie"])
