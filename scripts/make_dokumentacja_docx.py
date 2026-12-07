# -*- coding: utf-8 -*-
"""Generuje Dokumentacja_PodpisECC.docx na podstawie dokument.pdf + nowy modul ECC."""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

OUT = r"Dokumentacja_PodpisECC.docx"

doc = Document()
for section in doc.sections:
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
style.paragraph_format.line_spacing = 1.15
style.paragraph_format.space_after = Pt(6)


def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def add_heading_custom(text, level=1):
    p = doc.add_paragraph()
    if level == 0:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        set_run_font(r, 16, bold=True)
    elif level == 1:
        r = p.add_run(text)
        set_run_font(r, 14, bold=True)
        p.paragraph_format.space_before = Pt(14)
    else:
        r = p.add_run(text)
        set_run_font(r, 12, bold=True)
        p.paragraph_format.space_before = Pt(10)
    return p


def add_para(text, justify=True, first_line=True):
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if first_line:
        p.paragraph_format.first_line_indent = Cm(0.75)
    r = p.add_run(text)
    set_run_font(r, 12)
    return p


def add_bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.clear()
    r = p.add_run(text)
    set_run_font(r, 12)
    return p


def add_number(text):
    p = doc.add_paragraph(style="List Number")
    p.clear()
    r = p.add_run(text)
    set_run_font(r, 12)
    return p


def add_photo_placeholder(nr, title, description, where):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run("+" + "-" * 54 + "+")
    set_run_font(r, 10, color=RGBColor(0x66, 0x66, 0x66))

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run("[ MIEJSCE NA ZDJECIE {0} ]".format(nr))
    set_run_font(r2, 12, bold=True, color=RGBColor(0xB0, 0x00, 0x20))

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run(title)
    set_run_font(r3, 11, bold=True)

    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p4.paragraph_format.left_indent = Cm(1)
    p4.paragraph_format.right_indent = Cm(1)
    r4 = p4.add_run("Co ma byc na zdjeciu: " + description)
    set_run_font(r4, 10, italic=True)

    p5 = doc.add_paragraph()
    p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r5 = p5.add_run("Gdzie wstawic: " + where)
    set_run_font(r5, 10, italic=True, color=RGBColor(0x33, 0x33, 0x33))

    p6 = doc.add_paragraph()
    p6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p6.paragraph_format.space_after = Pt(10)
    r6 = p6.add_run("+" + "-" * 54 + "+")
    set_run_font(r6, 10, color=RGBColor(0x66, 0x66, 0x66))


# ========== TITLE ==========
for _ in range(2):
    doc.add_paragraph()
for line in [
    "AKADEMIA NAUK STOSOWANYCH",
    "W NOWYM SACZU",
    "Wydzial Nauk Inzynieryjnych",
    "Katedra Informatyki",
]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(line)
    set_run_font(r, 13, bold=True)

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("DOKUMENTACJA PROJEKTOWA"), 14, bold=True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("Kryptografia i teoria kodow"), 12)

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(
    p.add_run(
        "System podpisu cyfrowego z wykorzystaniem szyfru asymetrycznego ECC"
    ),
    14,
    bold=True,
)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(
    p.add_run("(ECDSA / OpenSSL + wlasne edukacyjne szyfrowanie ECC)"),
    11,
    italic=True,
)

doc.add_paragraph()
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("Autor: Adrian Gargula"), 12)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("Prowadzacy: prof. dr hab. inz. Jerzy Korostil"), 12)
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run_font(p.add_run("Nowy Sacz 2026"), 12)

doc.add_page_break()

# ========== TOC ==========
add_heading_custom("Spis tresci", 1)
for item in [
    "1. Opis i cel projektu",
    "2. Aspekty teoretyczne",
    "3. Wymagania funkcjonalne i niefunkcjonalne",
    "4. Projekt i architektura systemu",
    "5. Opis wybranych funkcji (ECDSA / OpenSSL)",
    "6. Wlasne szyfrowanie ECC (modul edukacyjny)",
    "7. Bezpieczenstwo systemu",
    "8. Podsumowanie i wnioski",
    "Bibliografia",
]:
    add_para(item, first_line=False, justify=False)

p = doc.add_paragraph()
set_run_font(
    p.add_run(
        "Uwaga: spis rysunkow i spis listingow celowo pominięto. "
        "W dokumencie sa miejsca na zrzuty ekranu z opisem, co ma byc na zdjeciu."
    ),
    10,
    italic=True,
)

doc.add_page_break()

# ========== 1 ==========
add_heading_custom("1. Opis i cel projektu", 1)
add_heading_custom("1.1. Wprowadzenie", 2)
add_para(
    "Wspolczesna wymiana informacji elektronicznej wymaga potwierdzenia, ze dokument "
    "pochodzi od wlasciwego nadawcy i nie zostal zmieniony. Rozwiazaniem jest podpis "
    "cyfrowy, stosowany miedzy innymi w bankowosci, administracji, obiegu dokumentow, "
    "podpisywaniu oprogramowania oraz protokolach komunikacyjnych."
)
add_para(
    "Podpis cyfrowy opiera sie na kryptografii asymetrycznej i parze kluczy: prywatnym "
    "(podpisywanie) oraz publicznym (weryfikacja). Alternatywa dla dlugich kluczy RSA "
    "jest ECC (Elliptic Curve Cryptography), ktorego bezpieczenstwo wynika z trudnosci "
    "ECDLP. Klucz ECC o dlugosci 256 bitow zapewnia poziom ochrony zblizony do RSA-3072."
)
add_para(
    "Projekt ma na celu praktyczne poznanie nowoczesnych algorytmow kryptograficznych "
    "oraz zasad ich poprawnej implementacji. Oprocz produkcyjnego podpisu ECDSA "
    "(OpenSSL) aplikacja zawiera drugi, edukacyjny modul: wlasna arytmetyke punktow "
    "na malej krzywej oraz szyfrowanie Alicja->Bob (wspolny punkt + XOR) z wizualizacja."
)

add_heading_custom("1.2. Cel projektu", 2)
add_para(
    "Glownym celem projektu jest zaprojektowanie i zaimplementowanie systemu podpisu "
    "cyfrowego wykorzystujacego ECC, w oparciu o algorytm ECDSA oraz funkcje skrotu "
    "SHA-256 (biblioteka OpenSSL)."
)
add_para(
    "Cele szczegolowe obejmuja: analize podstaw ECC i ECDSA, implementacje generowania "
    "kluczy, SHA-256, podpisywania i weryfikacji, testy negatywne (zmiana dokumentu / "
    "zly klucz), porownanie wydajnosci ECC vs RSA oraz w czesci edukacyjnej wlasna "
    "arytmetyke krzywej, generowanie kluczy, szyfrowanie i odszyfrowanie z rysunkiem krzywej."
)

add_heading_custom("1.3. Zakres projektu", 2)
add_para(
    "Zakres obejmuje czesc teoretyczna, architekture, implementacje aplikacji webowej "
    "(C++ + UI), testy, pomiar wydajnosci, analize bezpieczenstwa oraz instrukcje obslugi."
)
add_para(
    "Poza zakresem pozostaja PKI, kwalifikowany podpis elektroniczny oraz zastosowania "
    "produkcyjne wymagajace certyfikacji. Wlasny modul ECC ma charakter wylacznie "
    "edukacyjny (male krzywe toy, XOR zamiast AES) i nie zastepuje OpenSSL."
)

# ========== 2 ==========
add_heading_custom("2. Aspekty teoretyczne", 1)
add_heading_custom("2.1. Kryptografia asymetryczna i krzywe eliptyczne", 2)
add_para(
    "Kryptografia asymetryczna opiera sie na parze powiazanych kluczy: publicznym oraz "
    "prywatnym. Bezpieczenstwo wynika z problemow trudnych do odwrocenia, w tym ECDLP."
)
add_para(
    "Krzywa eliptyczna nad cialem skonczonym Fp jest zbiorem punktow (x, y) spelniajacych "
    "rownanie y^2 = x^3 + a x + b (mod p), przy warunku niesingularnosci. Do krzywej "
    "dolacza sie punkt w nieskonczonosci O. Podstawowa operacja jest mnozenie skalarne k*P."
)
add_para(
    "W module podpisu stosowana jest standaryzowana krzywa secp256r1 (NIST P-256). "
    "W module edukacyjnym uzywane sa male krzywe (Toy-97, Toy-83, Toy-251), aby dalo "
    "sie narysowac punkty i policzyc je w kodzie C++."
)

add_heading_custom("2.2. Funkcje skrotu SHA-256", 2)
add_para(
    "Funkcja skrotu przeksztalca wiadomosc dowolnej dlugosci w skrot o stalej dlugosci. "
    "SHA-256 (FIPS 180-4) generuje 256-bitowy skrot. W projekcie SHA-256 jest uzywane "
    "wylacznie w module podpisu ECDSA (OpenSSL): podpisywany jest skrot dokumentu, "
    "nie cala tresc."
)
add_para(
    "Wlasne szyfrowanie ECC nie korzysta z SHA-256 — tekst jest mieszany operacja XOR "
    "ze strumieniem wyprowadzonym ze wspolnego punktu S na krzywej."
)

add_heading_custom("2.3. Podpis cyfrowy i algorytm ECDSA", 2)
add_para(
    "Podpis cyfrowy laczy tresc dokumentu z kluczem prywatnym autora. Zapewnia "
    "uwierzytelnienie, integralnosc i niezaprzeczalnosc (przy tajnosci klucza prywatnego). "
    "ECDSA (FIPS 186-5) realizowany jest przez OpenSSL (EVP)."
)

add_heading_custom("2.4. Wspolny sekret i XOR (modul edukacyjny)", 2)
add_para(
    "W module wlasnego ECC Alicja szyfruje do Boba podobnie jak w ECDH: losuje k, "
    "liczy C1 = k*G oraz wspolny punkt S = k*Q (Q = d*G to klucz publiczny Boba). "
    "Bob odzyskuje to samo S jako d*C1, bo d*(k*G) = k*(d*G)."
)
add_para(
    "XOR miesza bajty wiadomosci ze strumieniem z punktu S i jest odwacalny tym samym "
    "strumieniem. Na poczatku payloadu doklejany jest magiczny naglowek \"ECC!\" — jesli "
    "odszyfrowanie nie zaczyna sie od tego znacznika, wynik uznaje sie za nieudany "
    "(zly klucz / uszkodzone dane). Naglowek nie pochodzi ze standardu: to wlasny "
    "znacznik formatu projektu."
)

# ========== 3 ==========
add_heading_custom("3. Wymagania funkcjonalne i niefunkcjonalne", 1)
add_heading_custom("3.1. Wymagania funkcjonalne", 2)
add_bullet("Generowanie pary kluczy ECDSA (secp256r1), opcjonalne haslo PEM (AES-256-CBC).")
add_bullet("Obliczanie SHA-256 dokumentu, podpis ECDSA, weryfikacja pozytywna/negatywna.")
add_bullet("Pomiar wydajnosci ECC vs RSA-3072.")
add_bullet(
    "Modul edukacyjny: wybor krzywej toy, klucze Alicji i Boba, szyfrowanie do Q Boba, "
    "odszyfrowanie, testy negatywne, animacja G->C1->S, eksport/import JSON, historia, PNG krzywej."
)
add_heading_custom("3.2. Wymagania niefunkcjonalne", 2)
add_bullet("Lokalna aplikacja webowa (C++17, CMake, OpenSSL, cpp-httplib).")
add_bullet("Czytelne komunikaty bledow, limity uploadu, brak stalego przechowywania kluczy prywatnych na serwerze.")
add_bullet("Krzywe toy wylacznie do nauki — nie do produkcji.")

# ========== 4 ==========
add_heading_custom("4. Projekt i architektura systemu", 1)
add_heading_custom("4.1. Architektura i przeplyw dzialania", 2)
add_para(
    "System jest lokalna aplikacja webowa: serwer HTTP w C++ udostepnia UI z katalogu "
    "web/ oraz endpointy REST. W interfejsie sa dwie karty: (1) podpis ECDSA przez "
    "OpenSSL, (2) wlasne szyfrowanie ECC z wizualizacja krzywej."
)
add_para(
    "Przeplyw podpisu: generowanie kluczy PEM -> SHA-256 dokumentu -> ECDSA -> "
    "weryfikacja kluczem publicznym. Przeplyw wlasnego ECC: wybor krzywej -> klucze "
    "Alicji/Boba -> szyfrowanie do Q Boba (C1, S, XOR) -> odszyfrowanie d Boba / testy negatywne."
)

add_photo_placeholder(
    1,
    "Architektura aplikacji (schemat lub zrzut UI z dwiema kartami)",
    "Widok przegladarki http://127.0.0.1:8080/ z wyraznie widocznymi dwiema kartami: "
    "\"Podpis ECDSA (OpenSSL)\" oraz \"Wlasne szyfrowanie ECC\". Ewentualnie prosty "
    "schemat: Przegladarka -> Serwer C++ -> OpenSSL / custom_ecc.",
    "rozdzial 4.1, zaraz pod opisem architektury",
)

add_heading_custom("4.2. Technologie i parametry kryptograficzne", 2)
add_para(
    "Jezyk C++17, OpenSSL (EVP) do SHA-256 / secp256r1 / ECDSA, cpp-httplib, CMake >= 3.16, "
    "UI HTML/CSS/JS. Modul edukacyjny: wlasna arytmetyka w custom_ecc.cpp (bez OpenSSL "
    "do operacji na punktach)."
)
add_para(
    "Krzywe edukacyjne: Toy-97 (p=97), Toy-83 (p=83), Toy-251 (p=251, n=257). Parametry "
    "widac w tabeli UI (p, a, b, G, n, |E|)."
)

add_heading_custom("4.3. Przechowywanie danych", 2)
add_para(
    "Klucze ECDSA i podpis wymieniane sa jako pliki PEM / DER pobierane przez uzytkownika. "
    "Na serwerze pliki tymczasowe sa usuwane po zadaniu. Sesja wlasnego ECC moze byc "
    "eksportowana do JSON (klucze toy + szyfrogram) wylacznie lokalnie w przegladarce."
)

add_heading_custom("4.4. Struktura modulow aplikacji", 2)
add_bullet("keys, hash, signature, utils — OpenSSL (ECDSA / SHA-256).")
add_bullet("custom_ecc — wlasna arytmetyka, klucze, szyfrowanie/odszyfrowanie XOR.")
add_bullet("main — serwer HTTP, endpointy /api/... oraz /api/custom/...")
add_bullet("web/ — index.html, app.js (podpis), custom.js + curve.js (wlasne ECC).")
add_bullet("scripts/test_flow.ps1, scripts/test_custom_ecc.py — testy automatyczne.")

# ========== 5 ==========
add_heading_custom("5. Opis wybranych funkcji (ECDSA / OpenSSL)", 1)
add_heading_custom("5.1. Generowanie pary kluczy", 2)
add_para(
    "Tworzony jest kontekst EVP_PKEY dla EC, ustawiana krzywa secp256r1, generowana "
    "para (d, Q=d*G). Klucze zwracane jako PEM; opcjonalne haslo szyfruje klucz prywatny AES-256-CBC."
)
add_heading_custom("5.2. Obliczanie skrotu i podpis", 2)
add_para(
    "SHA-256 liczone strumieniowo (EVP_MD_CTX). Podpis: e = H(m), nastepnie "
    "EVP_PKEY_sign z EVP_sha256; wynik DER."
)
add_heading_custom("5.3. Weryfikacja", 2)
add_para(
    "Ponowne SHA-256 + EVP_PKEY_verify. Wynik 1 — prawidlowy, 0 — nieprawidlowy. "
    "Bledy I/O/formatu sa osobnymi wyjatkami."
)

add_photo_placeholder(
    2,
    "Podpis ECDSA — happy path",
    "Zrzut karty OpenSSL po poprawnej weryfikacji: widac klucze, podpisany dokument "
    "i komunikat \"podpis PRAWIDLOWY\" (zielony toast/panel).",
    "rozdzial 5, po opisie weryfikacji",
)

add_photo_placeholder(
    3,
    "Podpis ECDSA — test negatywny",
    "Zrzut po zmianie 1 znaku w dokumencie (lub zlym kluczu publicznym): komunikat "
    "\"podpis NIEPRAWIDLOWY\".",
    "rozdzial 5, obok scenariusza negatywnego",
)

add_heading_custom("5.4. Instrukcja obslugi — karta OpenSSL", 2)
add_number("Zbudowac aplikacje (CMake) i uruchomic build/bin/podpis_ecc.exe.")
add_number("Otworzyc http://127.0.0.1:8080/.")
add_number("Wygenerowac klucze, pobrac private.pem i public.pem.")
add_number("Podpisac dokument, pobrac .sig, zweryfikowac (OK).")
add_number("Zmienic dokument / uzyc zlego klucza (FAIL).")
add_number("Opcjonalnie: benchmark ECC vs RSA oraz scripts/test_flow.ps1.")

# ========== 6 ==========
add_heading_custom("6. Wlasne szyfrowanie ECC (modul edukacyjny)", 1)
add_heading_custom("6.1. Idea", 2)
add_para(
    "Modul pokazuje arytmetyke punktow bez OpenSSL. Alicja szyfruje do publicznego Q Boba. "
    "Odszyfrowanie wymaga prywatnego d Boba. To nie jest podpis — demonstracja wspolnego "
    "sekretu i XOR."
)

add_heading_custom("6.2. Generowanie kluczy", 2)
add_para(
    "Dla wybranej krzywej losowane jest d z zakresu 1..n-1, nastepnie Q = d*G (funkcja mul "
    "w custom_ecc.cpp). Osobno generuje sie klucze Alicji i Boba. Endpoint: "
    "POST /api/custom/generate-keys. UI: custom.js zapisuje wynik w state.alice / state.bob."
)

add_heading_custom("6.3. Szyfrowanie (powstanie szyfrogramu)", 2)
add_para(
    "Wejscie: wiadomosc + Q Boba. Losowane jest k (wzglednie pierwsze z n). Liczone: "
    "C1 = k*G oraz S = k*Q. Payload = \"ECC!\" + wiadomosc. Ze wspolrzednych S powstaje "
    "strumien bajtow (keystream_from_point). Kazdy bajt payloadu jest XOR-owany ze "
    "strumieniem; wynik zapisywany jako hex (ciphertext). Razem z szyfrogramem przekazywane jest C1."
)

add_heading_custom("6.4. Odszyfrowanie", 2)
add_para(
    "Bob liczy S' = d*C1, odtwarza strumien, XOR-uje hex, sprawdza \"ECC!\". Alicja "
    "(inne d) dostaje FAIL. Analogicznie FAIL przy zepsutym C1 lub zepsutym szyfrogramie."
)

add_photo_placeholder(
    4,
    "Wlasne ECC — krzywa i parametry",
    "Karta \"Wlasne szyfrowanie ECC\": wybrana krzywa (np. Toy-97), tabela parametrow "
    "(p, a, b, G, n, |E|) oraz canvas z narysowana krzywa i punktem G.",
    "rozdzial 6.1-6.2",
)

add_photo_placeholder(
    5,
    "Wlasne ECC — klucze Alicji i Boba",
    "Panel po wygenerowaniu kluczy: widoczne rozne d oraz Q Alicji i Boba; na krzywej zaznaczony punkt Q.",
    "rozdzial 6.2",
)

add_photo_placeholder(
    6,
    "Wlasne ECC — szyfrowanie i animacja",
    "Po kliknieciu \"Szyfruj publicznym Boba\": hex szyfrogramu, wartosci k, C1, S oraz "
    "animacja/zaznaczenie punktow G -> C1 -> S na canvas.",
    "rozdzial 6.3",
)

add_photo_placeholder(
    7,
    "Wlasne ECC — Bob OK, Alicja FAIL",
    "Dwa zrzuty lub jeden zlozony: odszyfrowanie jako Bob (OK + odzyskany tekst) oraz "
    "jako Alicja (FAIL + toast z porownaniem d Alicji vs d Boba).",
    "rozdzial 6.4",
)

add_photo_placeholder(
    8,
    "Wlasne ECC — zepsuty C1 / szyfrogram",
    "Toast lub panel wyniku z porownaniem: C1 podany vs oczekiwany albo szyfrogram "
    "podany vs oczekiwany (testy negatywne).",
    "rozdzial 6.4",
)

add_heading_custom("6.5. Pliki i endpointy", 2)
add_bullet("Matematyka: include/custom_ecc.hpp, src/custom_ecc.cpp")
add_bullet("API: src/main.cpp — /api/custom/curves, /curve, /generate-keys, /encrypt, /decrypt")
add_bullet("UI: web/index.html, web/static/custom.js, web/static/curve.js")
add_bullet("Test: scripts/test_custom_ecc.py (oczekiwany komunikat CUSTOM ECC ALL OK)")

add_heading_custom("6.6. Scenariusz demo na obrone", 2)
add_number("Wybrac Toy-97 (czytelny rysunek).")
add_number("Generowac klucze Alicji i Boba.")
add_number("Wpisac wiadomosc, szyfrowac do Boba, pokazac animacje.")
add_number("Odszyfrowac jako Bob -> OK.")
add_number("Odszyfrowac jako Alicja -> FAIL.")
add_number("Zepsuty C1 / szyfrogram -> FAIL; opcjonalnie PNG i eksport JSON.")

# ========== 7 ==========
add_heading_custom("7. Bezpieczenstwo systemu", 1)
add_heading_custom("7.1. Ochrona klucza prywatnego", 2)
add_para(
    "Klucz prywatny ECDSA nie trafia do pliku podpisu. Na serwerze jest tylko chwilowo. "
    "Zalecane haslo PEM. Odpowiedzialnosc za plik spoczywa na uzytkowniku."
)
add_heading_custom("7.2. Losowosc w ECDSA", 2)
add_para(
    "Wartosc k w ECDSA dobiera OpenSSL. Nie generuje sie jej recznie w aplikacji."
)
add_heading_custom("7.3. Ograniczenia", 2)
add_bullet("Brak PKI — weryfikacja potwierdza zgodnosc z kluczem, nie tozsamosc osoby.")
add_bullet("Modul toy ECC nie jest kryptografia produkcyjna (male p, XOR zamiast AEAD).")
add_bullet("Ataki kwantowe / kanaly boczne poza zakresem.")

# ========== 8 ==========
add_heading_custom("8. Podsumowanie i wnioski", 1)
add_para(
    "Zrealizowano lokalna aplikacje webowa: podpis ECDSA (secp256r1, SHA-256, OpenSSL) "
    "oraz edukacyjny modul wlasnej arytmetyki ECC z szyfrowaniem Alicja->Bob, "
    "wizualizacja i testami negatywnymi."
)
add_para(
    "Projekt demonstruje uwierzytelnienie, integralnosc i niezaprzeczalnosc w module "
    "podpisu oraz idee wspolnego sekretu na krzywej w module edukacyjnym. Do produkcji "
    "sluzy wylacznie sciezka OpenSSL; krzywe toy sluza do nauki."
)

# ========== BIBLIOGRAPHY ==========
doc.add_page_break()
add_heading_custom("Bibliografia", 1)
refs = [
    "[1] National Institute of Standards and Technology. FIPS PUB 180-4: Secure Hash Standard (SHS). FIPS 180-4. NIST, 2015. doi: 10.6028/NIST.FIPS.180-4.",
    "[2] National Institute of Standards and Technology. FIPS PUB 186-5: Digital Signature Standard (DSS). FIPS 186-5. NIST, 2023. doi: 10.6028/NIST.FIPS.186-5.",
    "[3] Elaine Barker. Recommendation for Key Management: Part 1 - General. SP 800-57 Part 1 Rev. 5. NIST, 2020. doi: 10.6028/NIST.SP.800-57pt1r5.",
    "[4] OpenSSL Cryptography and SSL/TLS Toolkit — Documentation. Interfejs EVP: EC, ECDSA, SHA-256, PEM. OpenSSL Software Foundation, 2024. https://www.openssl.org/docs/.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-1.0)
    set_run_font(p.add_run(ref), 11)

doc.save(OUT)
print("SAVED", OUT)
