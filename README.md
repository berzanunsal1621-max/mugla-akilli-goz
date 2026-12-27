# Muğla Akıllı Göz — Veri Entegre Altyapı Yönetimi

🏆 **Muğla Akıllı Şehir Hackathonu 2026 MVP Projesi**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Built with Gemini](https://img.shields.io/badge/Built%20with-Gemini%202.5%20Flash-blue)](https://deepmind.google/technologies/gemini/)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Dash](https://img.shields.io/badge/Framework-Dash-00cc96.svg)](https://dash.plotly.com)

> Araç içi kameradan yatırım kararına — haftalar değil, dakikalar içinde.

Muğla Akıllı Göz, araç içi kamera görüntülerini (dashcam) yapay zeka ile işleyerek yol durumunu analiz eden, otonom hasar tespiti yapan ve belediyeler/altyapı kurumları için akıllı karar destek mekanizması sunan bir platformdur. 

## Projenin Amacı

Muğla'nın geniş ve dağınık coğrafyasında (13 ilçe, yüzlerce mahalle), yol altyapısının kontrolü geleneksel yöntemlerle hem çok pahalı hem de çok yavaştır. Muğla Akıllı Göz:
- 📹 Mevcut belediye araçlarına (çöp kamyonları, zabıta araçları vb.) takılan ucuz kameralarla veri toplar.
- 🗺️ Yapay zeka ile yoldaki çukurları, çatlakları ve yüzey kalitesini otomatik belirler.
- 📊 Toplanan veriyi GPX koordinatlarıyla eşleştirerek harita üzerinde interaktif bir "Yol Sağlığı Haritası" oluşturur.

## Özellikler

- **Yapay Zeka Destekli Vizyon:** Gemini 2.5 Flash API kullanarak her kareyi analiz eder (çukurlar, yüzey durumu, yol güvenliği).
- **Interaktif Harita:** Analiz edilen yolları hasar durumuna göre (İyi/Orta/Kötü) renkli şeritler olarak haritada gösterir.
- **Detaylı Görünüm:** Haritadaki herhangi bir noktaya tıklandığında o bölgenin gerçek dashcam fotoğrafını ve analiz detaylarını pop-up olarak açar.
- **Otomatik Raporlama:** Tüm analizleri birleştirerek PDF formatında yatırım ve önceliklendirme raporu üretir.

## Hızlı Başlangıç

### Gereksinimler
- Python 3.11+
- Gemini API Key (Analiz yapmak için gereklidir, demolar için cache verisi mevcuttur)
- ffmpeg (Video işleme için): `sudo apt install ffmpeg` veya Windows için `ffmpeg.exe`

### Kurulum
```bash
git clone https://github.com/berzanunsal1621-max/mugla-akilli-goz.git
cd mugla-akilli-goz
pip install -r requirements.txt
```

### Çalıştırma
```bash
$env:GEMINI_API_KEY="anahtarınız"
python app.py
```
Ardından magyıcınızdan `http://localhost:8050` adresini açın.

## Teknoloji Yığını

| Bileşen | Teknoloji |
|-----------|-----------|
| **Framework** | Dash (Python) |
| **Yapay Zeka** | Gemini 2.5 Flash (Vision + Text) |
| **Harita** | dash-leaflet & OpenStreetMap |
| **Video İşleme** | OpenCV & ffmpeg |
| **Raporlama** | FPDF2 |

## Geliştirici

**Berzan Ünsal — Muğla Akıllı Şehir Hackathonu 2026**

- Gemini AI ve Dash Framework kullanılarak Muğla Akıllı Şehir Hackathonu için geliştirilmiştir.

## Lisans

MIT — detaylar için [LICENSE](LICENSE) dosyasına bakınız.
