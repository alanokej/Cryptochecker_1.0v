import customtkinter as ctk
from tkinter import messagebox
import requests
import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


#Funkcje API

def get_current_price(coin_id: str, vs_currency: str = "usd") -> dict:
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "ids": coin_id,
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": 1,
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h"
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        if not data:
            raise KeyError("Brak danych dla podanej kryptowaluty")
        coin_data = data[0]
        return {
            "price": coin_data.get("current_price"),
            "ath": coin_data.get("ath"),
            "atl": coin_data.get("atl"),
            "price_change_percentage_24h": coin_data.get("price_change_percentage_24h"),
            "total_volume_24h": coin_data.get("total_volume"),
            "circulating_supply": coin_data.get("circulating_supply"),
            "max_supply": coin_data.get("max_supply")
        }
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Błąd", f"Bład przy pobieraniu danych z API: {e}")
        return None
    except KeyError:
        messagebox.showerror("Błąd", "Niepoprawna kryptowaluta lub waluta")
        return None

def get_historical_price(coin_id: str, date: str, vs_currency: str = "usd") -> float:
    try:
        datetime.datetime.strptime(date, "%d-%m-%Y")
    except ValueError:
        messagebox.showerror("Błąd", "Data musi być w formacie dd-mm-yyyy")
        return None
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/history"
    params = {"date": date, "localization": "false"}
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()["market_data"]["current_price"][vs_currency]
    except Exception:
        messagebox.showerror("Błąd", "Brak danych dla tej daty")
        return None
def get_yearly_chart_data(coin_id: str, vs_currency: str = "usd") -> tuple:
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {
        "vs_currency": vs_currency,
        "days": 365
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        prices = response.json()["prices"]
        dates = [datetime.datetime.fromtimestamp(p[0] / 1000) for p in prices]
        values = [p[1] for p in prices]
        return dates, values
    except Exception as e:
        messagebox.showerror("Błąd wykresu", str(e))
        return None, None

def get_top_coins(vs_currency: str = "usd", top_n: int = 10) -> list:
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": top_n,
        "page": 1,
        "sparkline": "false"
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        messagebox.showerror("Błąd API", str(e))
        return []

#Funkcje GUI

def show_current_price():
    coin = current_coin_entry.get().lower().strip()
    currency = current_currency_entry.get().lower().strip()
    price = get_current_price(coin, currency)
    if price is not None:
        formatted = f"Aktualna cena {coin.upper()} w {currency.upper()}: {price['price']}\n"
        formatted += f"ATH: {price['ath']}\nATL: {price['atl']}\n"
        formatted += f"Zmiana 24h: {price['price_change_percentage_24h']}%\n"
        formatted += f"Volumen 24h: {price['total_volume_24h']}\n"
        formatted += f"Circulating supply: {price['circulating_supply']}\n"
        formatted += f"Max supply: {price['max_supply']}"
        result_current_price.set(formatted)
    else:
        result_current_price.set("Nie udało się pobrać ceny")

def show_historical_price():
    coin = hist_coin_entry.get().lower().strip()
    date = hist_date_entry.get().strip()
    currency = hist_currency_entry.get().lower().strip()
    price = get_historical_price(coin, date, currency)
    if price is not None:
        result_historical_price.set(f"Cena {coin.upper()} w {currency.upper()} ({date}): {price}")
    else:
        result_historical_price.set("")

def show_top_coins():
    top_coins = get_top_coins()
    if not top_coins:
        return

    top_textbox.configure(state="normal")
    top_textbox.delete("1.0", "end")

    header = f"{'Rank':<6}{'Nazwa':<20}{'Symbol':<10}{'Cena (USD)':<15}{'Market Cap':<20}\n"
    separator = "-" * 75 + "\n"

    top_textbox.insert("end", header)
    top_textbox.insert("end", separator)

    for i, coin in enumerate(top_coins, start=1):
        line = (
            f"{i:<6}"
            f"{coin['name']:<20}"
            f"{coin['symbol'].upper():<10}"
            f"{coin['current_price']:<15,.2f}"
            f"{coin['market_cap']:<20,}\n"
        )
        top_textbox.insert("end", line)

    top_textbox.configure(state="disabled")

def show_chart():
    coin = chart_coin_entry.get().lower().strip()
    currency = chart_currency_entry.get().lower().strip()

    dates, prices = get_yearly_chart_data(coin, currency)
    if not dates:
        return

    for widget in chart_frame.winfo_children():
        widget.destroy()

    fig, ax = plt.subplots(figsize=(7, 2))

    ax.plot(dates, prices)
    ax.set_title(f"{coin.upper()} – ostatnie 12 miesięcy")
    ax.set_ylabel(currency.upper())
    ax.grid(True)

    ax.tick_params(axis="x", rotation=30)

    fig.autofmt_xdate()
    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

def toggle_theme(value):
    if value:
        ctk.set_appearance_mode("Light")
    else:
        ctk.set_appearance_mode("Dark")

def on_tab_change():
    current_tab: str = tab_view.get() #Nie czaje o co chodzi
    if current_tab == "Top kryptowaluty":
        show_top_coins()
    elif current_tab == "Aktualna cena":
        result_current_price.set("")
    elif current_tab == "Cena historyczna":
        result_historical_price.set("")
    elif current_tab == "Wykres":
        for widget in chart_frame.winfo_children():
            widget.destroy()
    else:
        pass

#Wygląd GUI

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

app = ctk.CTk()
app.title("Cryptochecker v1.0")
app.geometry("800x550")
app.resizable(False, False)

result_current_price = ctk.StringVar()
result_historical_price = ctk.StringVar()

tab_view = ctk.CTkTabview(app, width=760, height=510, command=on_tab_change)
tab_view.pack(pady=20)

tab_view.add("Start")
tab_view.add("Aktualna cena")
tab_view.add("Top kryptowaluty")
tab_view.add("Cena historyczna")
tab_view.add("Wykres")
tab_view.add("Ustawienia")

#Zakładka start
welcome_text = (
    "CryptoChecker v1.0 – Twój szybki dostęp do rynku kryptowalut\n\n"
    "Śledź ceny kryptowalut w czasie rzeczywistym, sprawdzaj ich "
    "historyczne wartości i poznaj Top 10 najpopularniejszych monet "
    "w prosty i czytelny sposób.\n\n"
    "Intuicyjna aplikacja desktopowa, która daje Ci pełną kontrolę nad "
    "rynkiem kryptowalut – wszystko w jednym miejscu, bez przeglądarki "
    "i w estetycznym interfejsie."
)

ctk.CTkLabel(
    tab_view.tab("Start"),
    text=welcome_text,
    font=ctk.CTkFont(size=20),
    justify="left",
    wraplength=740
).pack(pady=100, padx=10)

ctk.CTkLabel(
    tab_view.tab("Start"),
    text="© 2026 alanokej.",
    font=ctk.CTkFont(size=10),
    fg_color=None,
    justify="left"
).pack(pady=5, padx=10)

#Zakładka akutalna cena
current_tab = tab_view.tab("Aktualna cena")

main_card = ctk.CTkFrame(current_tab, corner_radius=25)
main_card.pack(padx=20, pady=20, fill="both", expand=True)

ctk.CTkLabel(
    main_card,
    text="Aktualna cena",
    font=ctk.CTkFont(size=22, weight="bold")
).pack(anchor="w", padx=20, pady=(20, 4))

ctk.CTkLabel(
    main_card,
    text="Sprawdź bieżącą cenę kryptowaluty",
    font=ctk.CTkFont(size=13),
    text_color="gray70"
).pack(anchor="w", padx=20, pady=(0, 15))

toolbar = ctk.CTkFrame(main_card, corner_radius=18)
toolbar.pack(fill="x", padx=20, pady=(0, 15))

ctk.CTkLabel(toolbar, text="Kryptowaluta").grid(row=0, column=0, padx=(15, 5), pady=(10, 0), sticky="w")
current_coin_entry = ctk.CTkEntry(toolbar, width=160, placeholder_text="bitcoin")
current_coin_entry.grid(row=1, column=0, padx=(15, 10), pady=(0, 10))

ctk.CTkLabel(toolbar, text="Waluta").grid(row=0, column=1, padx=5, pady=(10, 0), sticky="w")
current_currency_entry = ctk.CTkEntry(toolbar, width=100, placeholder_text="usd")
current_currency_entry.grid(row=1, column=1, padx=(5, 10), pady=(0, 10))

ctk.CTkButton(
    toolbar,
    text="Pobierz cenę",
    height=36,
    corner_radius=12,
    command=show_current_price
).grid(row=1, column=2, padx=(10, 15), pady=(0, 10))

result_card = ctk.CTkFrame(main_card, corner_radius=18, height=200, width=700)
result_card.pack(fill="both", expand=True, padx=20, pady=(0, 20))

ctk.CTkLabel(
    result_card,
    textvariable=result_current_price,
    font=ctk.CTkFont(size=15),
    wraplength=680,
    justify="center"
).pack(padx=15, pady=15, expand=True, fill="both")

#Zakładka top crypto
top_tab = tab_view.tab("Top kryptowaluty")

main_card = ctk.CTkFrame(top_tab, corner_radius=25)
main_card.pack(padx=20, pady=20, fill="both", expand=True)

ctk.CTkLabel(
    main_card,
    text="Top 10 kryptowalut",
    font=ctk.CTkFont(size=22, weight="bold")
).pack(anchor="w", padx=20, pady=(20, 4))

ctk.CTkLabel(
    main_card,
    text="Ranking według kapitalizacji rynkowej (Market Cap)",
    font=ctk.CTkFont(size=13),
    text_color="gray70"
).pack(anchor="w", padx=20, pady=(0, 15))

top_textbox = ctk.CTkTextbox(
    main_card,
    height=330,
    font=("Consolas", 13),
    corner_radius=12
)
top_textbox.pack(fill="both", expand=True, padx=20, pady=(0, 20))
top_textbox.configure(state="disabled")

hist_tab = tab_view.tab("Cena historyczna")

main_card = ctk.CTkFrame(hist_tab, corner_radius=25)
main_card.pack(padx=20, pady=20, fill="both", expand=True)

ctk.CTkLabel(
    main_card,
    text="Cena historyczna",
    font=ctk.CTkFont(size=22, weight="bold")
).pack(anchor="w", padx=20, pady=(20, 4))

ctk.CTkLabel(
    main_card,
    text="Sprawdź cenę kryptowaluty w wybranym dniu",
    font=ctk.CTkFont(size=13),
    text_color="gray70"
).pack(anchor="w", padx=20, pady=(0, 15))

toolbar = ctk.CTkFrame(main_card, corner_radius=18)
toolbar.pack(fill="x", padx=20, pady=(0, 15))

ctk.CTkLabel(toolbar, text="Kryptowaluta").grid(row=0, column=0, padx=(15, 5), pady=(10, 0), sticky="w")
hist_coin_entry = ctk.CTkEntry(toolbar, width=160, placeholder_text="bitcoin")
hist_coin_entry.grid(row=1, column=0, padx=(15, 10), pady=(0, 10))

ctk.CTkLabel(toolbar, text="Data").grid(row=0, column=1, padx=5, pady=(10, 0), sticky="w")
hist_date_entry = ctk.CTkEntry(toolbar, width=120, placeholder_text="dd-mm-yyyy")
hist_date_entry.grid(row=1, column=1, padx=(5, 10), pady=(0, 10))

ctk.CTkLabel(toolbar, text="Waluta").grid(row=0, column=2, padx=5, pady=(10, 0), sticky="w")
hist_currency_entry = ctk.CTkEntry(toolbar, width=100, placeholder_text="usd")
hist_currency_entry.grid(row=1, column=2, padx=(5, 10), pady=(0, 10))

ctk.CTkButton(
    toolbar,
    text="Pobierz cenę",
    height=36,
    corner_radius=12,
    command=show_historical_price
).grid(row=1, column=3, padx=(10, 15), pady=(0, 10))

result_card = ctk.CTkFrame(main_card, corner_radius=18)
result_card.pack(fill="x", padx=20, pady=(0, 20))

ctk.CTkLabel(
    result_card,
    textvariable=result_historical_price,
    font=ctk.CTkFont(size=15),
    wraplength=680,
    justify="center"
).pack(padx=15, pady=15, expand=True, fill="both")

#Zakładka Wykres

chart_tab = tab_view.tab("Wykres")

main_card = ctk.CTkFrame(chart_tab, corner_radius=25, height=500)
main_card.pack(padx=20, pady=(0,20), fill="both", expand=True)

ctk.CTkLabel(
    main_card,
    text="Roczny wykres ceny",
    font=ctk.CTkFont(size=22, weight="bold")
).pack(anchor="w", padx=20, pady=(20, 4))

ctk.CTkLabel(
    main_card,
    text="Dane historyczne z CoinGecko (ostatnie 12 miesięcy)",
    font=ctk.CTkFont(size=13),
    text_color="gray70"
).pack(anchor="w", padx=20, pady=(0, 15))

toolbar = ctk.CTkFrame(main_card, corner_radius=18)
toolbar.pack(fill="x", padx=20, pady=(0, 15))

ctk.CTkLabel(toolbar, text="Kryptowaluta").grid(row=0, column=0, padx=(15, 5), pady=(10, 0), sticky="w")
chart_coin_entry = ctk.CTkEntry(toolbar, width=160, placeholder_text="bitcoin")
chart_coin_entry.grid(row=1, column=0, padx=(15, 10), pady=(0, 10))

ctk.CTkLabel(toolbar, text="Waluta").grid(row=0, column=1, padx=5, pady=(10, 0), sticky="w")
chart_currency_entry = ctk.CTkEntry(toolbar, width=100, placeholder_text="usd")
chart_currency_entry.grid(row=1, column=1, padx=(5, 10), pady=(0, 10))

ctk.CTkButton(
    toolbar,
    text="Pokaż wykres",
    height=36,
    corner_radius=12,
    command=show_chart
).grid(row=1, column=2, padx=(10, 15), pady=(0, 10))

chart_frame = ctk.CTkFrame(main_card, height=340, corner_radius=20)
chart_frame.pack(fill="x", padx=20, pady=(0, 20))
chart_frame.pack_propagate(False)

#Zakładka ustawienia

settings_tab = tab_view.tab("Ustawienia")

main_card =  ctk.CTkFrame(settings_tab, corner_radius=25)
main_card.pack(padx=20, pady=(0, 20), fill="both", expand=True)

ctk.CTkLabel(
    main_card,
    text="Wybierz motyw aplikacji",
    font=ctk.CTkFont(size=22, weight="bold")
).pack(anchor="w", padx=20, pady=(20, 4))

switch_frame = ctk.CTkFrame(main_card, fg_color="transparent")
switch_frame.pack(expand=True, fill="both", pady=100)

theme_switch = ctk.CTkSwitch(
    switch_frame,
    text="Jasny motyw",
    command=lambda: toggle_theme(theme_switch.get()),
    onvalue=True,
    offvalue=False
)
theme_switch.pack(anchor="center")

if ctk.get_appearance_mode() == "Dark":
    theme_switch.deselect()
else:
    theme_switch.select()

app.mainloop()