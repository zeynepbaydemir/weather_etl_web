# Hava Durumu ETL Pipeline & Canlı İzleme Paneli

Seçili şehirler (**Antalya, İstanbul, Ankara, İzmir**) için **Open-Meteo API** üzerinden anlık hava durumu verilerini çeken (**Extract**), temizleyip yeni metrikler türeten (**Transform**) ve **UPSERT** mantığıyla güncel tutarak (**Load**) web arayüzünde sunan uçtan uca bir mini ETL projesidir.

<img width="1787" height="966" alt="image" src="https://github.com/user-attachments/assets/f4c496c3-5f21-4359-b992-a0c403adde74" />


---

## Özellikler

* **Gerçek Zamanlı Veri Çekimi (Extract):** API anahtarı gerektirmeyen Open-Meteo servisinden anlık sıcaklık, nem ve rüzgar hızı verileri toplanır.
* **Veri Dönüşümü & Feature Engineering (Transform):**
  * Eksik değerler temizlenir (`dropna`).
  * Rüzgar hızı `km/sa` biriminden `m/s` birimine dönüştürülür.
  * Sıcaklık eşik değerlerine göre kategorik etiketleme (`Soğuk`, `Ilık`, `Sıcak`) yapılır.
  * Tarih ve zaman damgaları yerel Türkçe formata (`GG.AA.YYYY SS:DD:sn`) çevrilir.
* **Tekil Kayıt Yönetimi / UPSERT (Load):** Her şehir arka planda benzersiz bir kimlikle (`city_id`) eşleştirilir. Pipeline her çalıştırıldığında mükerrer satır oluşturmak yerine mevcut şehrin verileri yerinde güncellenir; kullanıcı arayüzünde ID sütunu gösterilmez.
* **İnteraktif Web Arayüzü:** Flask ve Tailwind CSS ile geliştirilen dashboard üzerinden tek tıkla **ETL Çalıştır** süreci tetiklenebilir, özet şehir kartları ve güncel veri tablosu görüntülenebilir.
* **Otomatik Veritabanı Kurulumu:** `hava_durumu.db` dosyası uygulama ilk çalıştırıldığında otomatik olarak oluşturulur.

---

## Kullanılan Teknolojiler

* **Dil:** Python 3.10+
* **Veri İşleme & HTTP:** `pandas`, `requests`
* **Web Framework:** `Flask`
* **Veritabanı:** `SQLite3`
* **Arayüz:** HTML5, Tailwind CSS (CDN)

---

## 📂 Proje Yapısı

```text
hava_etl_web/
├── app.py                 # Flask sunucusu ve ETL (Extract-Transform-Load) akışı
├── requirements.txt       # Proje bağımlılıkları
├── .gitignore             # Yerel veritabanı ve önbellek dosyalarını hariç tutar
├── README.md              # Proje dokümantasyonu
└── templates/
    └── index.html         # Dashboard arayüzü 
```

## Kurulum ve Çalıştırma

1. Gerekli kütüphaneleri yükleyin:
 `pip install -r requirements.txt`

2. Uygulamayı başlatın: `python app.py`

3. Tarayıcınızda http://127.0.0.1:5000 adresine gidin ve "ETL Çalıştır" butonuna basarak canlı verileri çekin.
