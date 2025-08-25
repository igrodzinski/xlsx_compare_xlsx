import pandas as pd

def compare_files(old_file_path: str, new_file_path: str, key_column: str) -> pd.DataFrame:
    """
    Porównuje dwa pliki Excel i generuje raport różnic.

    Args:
        old_file_path (str): Ścieżka do "starego" pliku Excel.
        new_file_path (str): Ścieżka do "nowego" pliku Excel.
        key_column (str): Nazwa kolumny klucza (np. 'client_identified_id').

    Returns:
        pd.DataFrame: DataFrame zawierający raport zmian.
    """
    try:
        # Wczytanie obu plików do DataFrame
        df_old = pd.read_excel(old_file_path)
        df_new = pd.read_excel(new_file_path)
    except FileNotFoundError as e:
        print(f"Błąd: Nie znaleziono pliku - {e}")
        return pd.DataFrame()

    # Zmiana typu kolumny klucza na string, aby uniknąć problemów przy łączeniu
    df_old[key_column] = df_old[key_column].astype(str)
    df_new[key_column] = df_new[key_column].astype(str)

    # Połączenie obu DataFrame na podstawie klucza
    # Używamy outer join, aby uwzględnić klientów, którzy mogą istnieć tylko w jednym z plików
    df_merged = pd.merge(df_old, df_new, on=key_column, suffixes=('_old', '_new'), how='outer')

    # Przygotowanie wynikowego DataFrame, zaczynając od klucza
    df_result = pd.DataFrame()
    df_result[key_column] = df_merged[key_column]

    # Iteracja po kolumnach z oryginalnego pliku (pomijając klucz)
    columns_to_check = [col for col in df_old.columns if col != key_column]

    for col in columns_to_check:
        col_old = f"{col}_old"
        col_new = f"{col}_new"
        
        # Funkcja do generowania opisu zmiany dla każdego wiersza
        def get_change_description(row):
            val_old = row[col_old]
            val_new = row[col_new]
            
            # Obsługa przypadków, gdy wartość jest NaN (np. nowy/usunięty wiersz)
            if pd.isna(val_old) and not pd.isna(val_new):
                return f"DODANO WARTOŚĆ --> {val_new}"
            if not pd.isna(val_old) and pd.isna(val_new):
                return f"{val_old} --> USUNIĘTO WARTOŚĆ"
            if val_old != val_new:
                return f"{val_old} --> {val_new}"
            return "" # Brak zmiany

        df_result[col] = df_merged.apply(get_change_description, axis=1)

    return df_result

# --- UŻYCIE SKRYPTU ---

# 1. Podaj nazwy swoich plików
stary_plik = 'stary_plik.xlsx'
nowy_plik = 'nowy_plik.xlsx'
plik_wynikowy = 'raport_zmian.xlsx'

# 2. Podaj nazwę kolumny, która jest identyfikatorem klienta
kolumna_klucz = 'client_identified_id'

# UWAGA: Aby uruchomić poniższy kod, musisz stworzyć pliki 'stary_plik.xlsx' 
# i 'nowy_plik.xlsx' w tym samym folderze co skrypt.

# Wywołanie funkcji porównującej
# df_porownanie = compare_files(stary_plik, nowy_plik, kolumna_klucz)

# Zapisanie wyniku do pliku Excel, jeśli wynik nie jest pusty
# if not df_porownanie.empty:
#     df_porownanie.to_excel(plik_wynikowy, index=False)
#     print(f"Raport zmian został zapisany w pliku: {plik_wynikowy}")

