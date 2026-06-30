# Attribute Sensor Helper

**Attribute Sensor Helper** to niestandardowa integracja (custom component) dla Home Assistant, która umożliwia łatwe wyciągnięcie dowolnego atrybutu istniejącej encji i wystawienie go jako osobnego sensora bezpośrednio z interfejsu graficznego (GUI).

## Funkcje
- Wybór encji źródłowej i jej atrybutu bezpośrednio z GUI Home Assistant.
- Użycie natywnego selektora atrybutów Home Assistant.
- Możliwość konfiguracji nazwy sensora, jednostki miary (`unit_of_measurement`), klasy urządzenia (`device_class`), klasy stanu (`state_class`) oraz ikony.
- Opcjonalne zaawansowane przetwarzanie wartości:
  - Przemnożenie przez mnożnik (`multiplier`), np. przelicznik jednostek.
  - Zaokrąglenie do określonej precyzji (`round precision`).
  - Wymuszenie aktualizacji (`force_update`).
- Automatyczne śledzenie zmian stanu encji źródłowej.
- Automatyczna obsługa typów danych (boolean, integer, float, string) oraz wartości pustych (`null` / `None`).
- Zwracanie stanu `unavailable`, jeśli encja źródłowa lub wybrany atrybut przestaną istnieć.
- Możliwość edycji parametrów utworzonego sensora w dowolnym momencie za pomocą przycisku **Skonfiguruj** (Options Flow).

---

## Instalacja przez HACS

1. Upewnij się, że masz zainstalowany [HACS](https://hacs.xyz/).
2. Otwórz Home Assistant i przejdź do sekcji **HACS** -> **Integrations**.
3. Kliknij ikonę trzech kropek w prawym górnym rogu ekranu i wybierz **Custom repositories** (Niestandardowe repozytoria).
4. Wklej adres URL tego repozytorium: `https://github.com/djexit/attribute_sensor_helper`
5. Wybierz kategorię **Integration** i kliknij **Add**.
6. Pobierz integrację klikając **Download** w prawym dolnym rogu.
7. Uruchom ponownie Home Assistant.

---

## Konfiguracja w Home Assistant

Po zainstalowaniu i ponownym uruchomieniu HA:

1. Przejdź do **Ustawienia** (Settings) -> **Urządzenia oraz usługi** (Devices & services).
2. Kliknij **Dodaj integrację** (Add integration) w prawym dolnym rogu.
3. Wyszukaj i wybierz **Attribute Sensor Helper**.
4. W pierwszym kroku wybierz encję źródłową (np. `climate.heat_pump_wi_fi_controller_domestic_hot_water`).
5. W drugim kroku:
   - Wybierz atrybut (np. `tank_actual_temperature`).
   - Podaj nazwę sensora (np. `Temperatura CWU`).
   - Skonfiguruj opcjonalne parametry (jednostkę, klasy urządzenia/stanu, mnożnik, precyzję).
6. Zatwierdź formularz. Nowy sensor będzie gotowy do użycia pod nowo wygenerowaną encją (np. `sensor.temperatura_cwu`).

---

## Edycja ustawień

Jeśli chcesz zmienić nazwę sensora, jednostkę miary, mnożnik lub precyzję po jego utworzeniu:
1. Przejdź do **Ustawienia** -> **Urządzenia oraz usługi**.
2. Znajdź kafelek utworzonego sensora na liście integracji **Attribute Sensor Helper**.
3. Kliknij **Skonfiguruj** (Configure).
4. Zmień ustawienia i kliknij **Prześlij** (Submit). Zmiany zostaną zastosowane natychmiast.
