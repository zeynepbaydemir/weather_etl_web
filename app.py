import os
import sqlite3
from datetime import datetime
import pandas as pd
import requests
from flask import Flask, redirect, render_template, url_for

app = Flask(__name__)
DB_NAME = "hava_durumu.db"
API_URL = "https://api.open-meteo.com/v1/forecast"

SEHIRLER = [
    {"sehir": "Antalya", "lat": 36.8969, "lon": 30.7133},
    {"sehir": "İstanbul", "lat": 41.0082, "lon": 28.9784},
    {"sehir": "Ankara", "lat": 39.9334, "lon": 32.8597},
    {"sehir": "İzmir", "lat": 38.4237, "lon": 27.1428},
]


def init_db():
    """Veritabanı ve tablo yoksa başlangıçta oluşturur."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sehir_hava_durumu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sehir TEXT,
                olcum_zamani TEXT,
                sicaklik_c REAL,
                nem_orani INTEGER,
                ruzgar_hizi_kmh REAL,
                ruzgar_hizi_ms REAL,
                hissedilen_durum TEXT,
                etl_kayit_zamani TEXT
            )
        """)


def extract(sehir_listesi: list[dict]) -> list[dict]:
    ham_veriler = []
    for item in sehir_listesi:
        params = {
            "latitude": item["lat"],
            "longitude": item["lon"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "timezone": "Europe/Istanbul",
        }
        try:
            response = requests.get(API_URL, params=params, timeout=10)
            response.raise_for_status()
            current = response.json().get("current", {})
            ham_veriler.append({
                "sehir": item["sehir"],
                "olcum_zamani": current.get("time"),
                "sicaklik_c": current.get("temperature_2m"),
                "nem_orani": current.get("relative_humidity_2m"),
                "ruzgar_hizi_kmh": current.get("wind_speed_10m"),
            })
        except requests.RequestException as hata:
            print(f"[HATA] {item['sehir']}: {hata}")
    return ham_veriler


def transform(ham_veriler: list[dict]) -> pd.DataFrame:
    if not ham_veriler:
        return pd.DataFrame()

    df = pd.DataFrame(ham_veriler).dropna(subset=["sicaklik_c", "nem_orani"])
    df["olcum_zamani"] = df["olcum_zamani"].str.replace("T", " ")
    df["etl_kayit_zamani"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df["ruzgar_hizi_ms"] = (df["ruzgar_hizi_kmh"] / 3.6).round(2)

    def durum_belirle(c: float) -> str:
        if c < 10:
            return "Soğuk"
        elif c <= 22:
            return "Ilık"
        return "Sıcak"

    df["hissedilen_durum"] = df["sicaklik_c"].apply(durum_belirle)
    return df


def load(df: pd.DataFrame) -> None:
    if df.empty:
        return
    with sqlite3.connect(DB_NAME) as conn:
        df.to_sql("sehir_hava_durumu", conn, if_exists="append", index=False)


@app.route("/")
def index():
    init_db()
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        # Son 20 ETL kaydını getir
        kayitlar = conn.execute(
            "SELECT * FROM sehir_hava_durumu ORDER BY id DESC LIMIT 20"
        ).fetchall()
        # Her şehrin en güncel ölçümünü özet kartları için getir
        son_durum = conn.execute("""
            SELECT * FROM sehir_hava_durumu
            WHERE id IN (
                SELECT MAX(id) FROM sehir_hava_durumu GROUP BY sehir
            )
            ORDER BY sehir ASC
        """).fetchall()

    return render_template("index.html", kayitlar=kayitlar, son_durum=son_durum)


@app.route("/run-etl", methods=["POST"])
def run_etl():
    ham = extract(SEHIRLER)
    temiz = transform(ham)
    load(temiz)
    return redirect(url_for("index"))


@app.route("/clear", methods=["POST"])
def clear_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM sehir_hava_durumu")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)