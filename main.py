import sqlite3
from datetime import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

# Baza danych
conn = sqlite3.connect("data.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS zdarzenia (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        typ TEXT,
        czas TEXT
    )
""")
conn.commit()

def zapisz_zdarzenie(typ):
    czas = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO zdarzenia (typ, czas) VALUES (?, ?)", (typ, czas))
    conn.commit()
    return f"{typ} — {czas}"

def pobierz_ostatnie():
    cursor.execute("SELECT typ, czas FROM zdarzenia ORDER BY id DESC LIMIT 10")
    return cursor.fetchall()

# Interfejs
class GlownyEkran(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = 20
        self.spacing = 10

        self.etykieta = Label(text="Witaj! Naciśnij przycisk.", size_hint_y=0.1)

        przycisk_sen = Button(text="Kładę się spać", size_hint_y=0.1)
        przycisk_sen.bind(on_press=self.kladę_sie_spac)

        przycisk_pobudka = Button(text="Wstaję", size_hint_y=0.1)
        przycisk_pobudka.bind(on_press=self.wstaje)

        self.lista = Label(text=self.pobierz_tekst(), size_hint_y=None, valign="top")
        self.lista.bind(texture_size=self.lista.setter("size"))

        scroll = ScrollView(size_hint_y=0.7)
        scroll.add_widget(self.lista)

        self.add_widget(self.etykieta)
        self.add_widget(przycisk_sen)
        self.add_widget(przycisk_pobudka)
        self.add_widget(scroll)

    def pobierz_tekst(self):
        wyniki = pobierz_ostatnie()
        if not wyniki:
            return "Brak zdarzeń."
        return "\n".join(f"{w[1]} — {w[0]}" for w in wyniki)

    def kladę_sie_spac(self, instance):
        wynik = zapisz_zdarzenie("położenie spać")
        self.etykieta.text = wynik
        self.lista.text = self.pobierz_tekst()

    def wstaje(self, instance):
        wynik = zapisz_zdarzenie("pobudka")
        self.etykieta.text = wynik
        self.lista.text = self.pobierz_tekst()

class SleepApp(App):
    def build(self):
        return GlownyEkran()

SleepApp().run()