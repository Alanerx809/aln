import sys

# -------------------------
# Wczytanie pliku
# -------------------------

if len(sys.argv) > 1:
    plik = sys.argv[1]
else:
    plik = input("Odpal plik .aln: ")

with open(plik, "r", encoding="utf-8") as f:
    linie = f.readlines()

# -------------------------
# Zmienne i stan
# -------------------------

variablesInt = 0
variables = {}

# stos bloków (obsługuje zagnieżdżenia)
stos_blokow = []


# -------------------------
# Funkcja wykonująca pojedynczą linię
# -------------------------

def wykonaj_linie(linia):
    linia = linia.strip()

    # zwykły print
    if linia.startswith("> ") and not linia.startswith("> !"):
        print(linia[2:])
        return

    # input: :x
    if linia.startswith(":"):
        nazwa = linia[1:].strip()
        if nazwa in variables:
            variables[nazwa]["wartosc"] = input().strip()
        else:
            print(f"Nieznana zmienna: {nazwa}")
        return

    # komentarz
    if linia.startswith("#"):
        return

    # tekst z interpolacją @
    if linia.startswith("@"):
        string = linia[1:]
        slowa = string.split(" ")

        for slowo in slowa:
            if slowo.startswith("$"):
                nazwa = slowo[1:]
                if nazwa in variables:
                    string = string.replace(slowo, variables[nazwa]["wartosc"])
                else:
                    print(f"Nieznana zmienna: {nazwa}")

        print(string)
        return

    # wypisanie zmiennej >!x
    if linia.startswith("> !") or linia.startswith(">!"):
        zmienna = linia.replace("> !", "").replace(">!", "").strip()
        if zmienna in variables:
            print(variables[zmienna]["wartosc"])
        else:
            print(f"Nieznana zmienna: {zmienna}")
        return

    # definicja zmiennej
    if linia.startswith("var"):
        nazwa, wartosc = linia.split("=", 1)
        nazwa = nazwa.replace("var", "").strip()
        global variablesInt
        variablesInt += 1
        id = f"var{variablesInt}"
        variables[nazwa] = {"id": id, "wartosc": wartosc.strip()}
        return

    # działania matematyczne
    if linia.startswith("<>"):
        dzialanie = linia.replace("<>", "").strip()

        zmienna_docelowa = None
        if "-->" in dzialanie:
            dzialanie, zmienna_docelowa = dzialanie.split("-->", 1)
            dzialanie = dzialanie.strip()
            zmienna_docelowa = zmienna_docelowa.strip()

        skladniki = dzialanie.split("+")
        wynik = 0

        for skladnik in skladniki:
            skladnik = skladnik.strip()

            if skladnik.startswith("@"):
                nazwa = skladnik[1:]
                if nazwa in variables:
                    wynik += int(variables[nazwa]["wartosc"])
                else:
                    print(f"Nieznana zmienna: {nazwa}")
            else:
                wynik += int(skladnik)

        if zmienna_docelowa:
            if zmienna_docelowa in variables:
                variables[zmienna_docelowa]["wartosc"] = str(wynik)
            else:
                print(f"Nieznana zmienna: {zmienna_docelowa}")
        return


# -------------------------
# GŁÓWNA PĘTLA INTERPRETERA
# -------------------------

for linia in linie:
    linia = linia.strip()

    # jeśli jesteśmy w jakimkolwiek bloku
    if stos_blokow:
        if linia == "}":
            # zamykamy blok
            blok = stos_blokow.pop()

            if blok["wykonaj"]:
                for l in blok["linie"]:
                    wykonaj_linie(l)

            continue
        else:
            # dodajemy linie do aktualnego bloku
            stos_blokow[-1]["linie"].append(linia)
            continue

    # IF w stylu ? warunek {
    if linia.startswith("?"):
        warunek = linia[1:].strip()

        if warunek.endswith("{"):
            warunek = warunek[:-1].strip()

        lewa, operator, prawa = warunek.split(" ")

        # pobieranie zmiennych
        if lewa.startswith("@"):
            lewa = variables[lewa[1:]]["wartosc"]

        if prawa.startswith("@"):
            prawa = variables[prawa[1:]]["wartosc"]

        # konwersja liczbowa
        try:
            lewa = int(lewa)
        except:
            pass

        try:
            prawa = int(prawa)
        except:
            pass

        wykonaj = False

        if operator == "==" and lewa == prawa:
            wykonaj = True
        elif operator == "!=" and lewa != prawa:
            wykonaj = True
        elif operator == ">" and lewa > prawa:
            wykonaj = True
        elif operator == "<" and lewa < prawa:
            wykonaj = True
        elif operator == ">=" and lewa >= prawa:
            wykonaj = True
        elif operator == "<=" and lewa <= prawa:
            wykonaj = True

        # dodajemy nowy blok na stos
        stos_blokow.append({
            "wykonaj": wykonaj,
            "linie": []
        })
        continue

    # normalne linie
    wykonaj_linie(linia)

input("Naciśnij ENTER, aby zamknąć...")
