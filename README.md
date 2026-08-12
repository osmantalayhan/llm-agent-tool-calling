---
title: Agentic Flight Booking Assistant
emoji: ✈️
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 4.36.1
app_file: app.py
pinned: false
---

# Agentic Flight Booking Assistant (Tool Calling Mimarisi)

Bu proje, açık kaynaklı `Qwen/Qwen2.5-3B-Instruct` dil modelinin dış bir veritabanı (SQLite) ile etkileşime girerek uçuş arama ve bilet rezervasyonu işlemlerini otonom olarak gerçekleştirdiği bir **Tool-Calling** (Araç Çağırma) uygulamasıdır. 

Yapay Zeka Mimarisi Eğitimi Hafta 3.2 ödev gereksinimleri (Okuma/Yazma) doğrultusunda geliştirilmiştir.

## Ödev Gereksinimlerinin Karşılanması

1. **Custom Chat Template (1. Ödev):** Proje dizininde `chat_template.jinja` dosyası yer almaktadır. Bu şablon, modelin `user`, `system`, `assistant` ve `tool` çağrılarını doğru formatta üretmesini ve ayrıştırmasını sağlayan özel bir Jinja2 yapısıdır.
2. **Model ve Tool-Calling (2. Ödev):** Qwen 2.5 modeli kullanılmış ve XML ayrıştırma yöntemiyle otonom araç çağırma mekanizması kurulmuştur.
3. **Veritabanı Entegrasyonu (SQLite):** Sistem, dış bir servisi taklit etmek yerine SQLite kullanarak doğrudan **veri okuma** ve **veri yazma** kuralını eksiksiz uygular.
   - **Okuma (Read):** Uçuş listeleme (`search_flights`) ve PNR sorgulama (`check_reservation`).
   - **Yazma (Write):** Veritabanına yeni bilet (PNR) kaydetme ve koltuk sayısını düşürme (`book_ticket`).
4. **Halüsinasyon Engelleme:** Model kendi kafasından uçuş uydurmaz, sadece araçların (tools) veritabanından getirdiği gerçek JSON verilerine dayanarak Türkçe yanıt üretir.
5. **Şeffaf Mimari (Gradio):** Önceki ödevdeki başarı standardı korunarak arka plandaki düşünce adımları (`[Turn 1] Araç Çağrısı...`) kullanıcıya (Gradio arayüzüne) anlık olarak yansıtılır.

## Geliştirilen Araçlar (Tools)
- `search_flights(departure, destination)`: Kalkış ve varış noktasına göre müsait uçuşları DB'den getirir.
- `book_ticket(flight_id, passenger_name)`: İlgili uçuşa bilet oluşturur, veritabanına yazar ve benzersiz bir PNR kodu döner.
- `check_reservation(pnr_code)`: PNR kodu ile biletin durumunu DB'den okur.

## Kurulum ve Çalıştırma
Projeyi yerel makinenizde çalıştırmak için terminale şu kodları girebilirsiniz:
```bash
pip install -r requirements.txt
python app.py
```
*(Not: Uygulama ilk kez çalıştığında `airport.db` isimli SQLite veritabanı otomatik olarak oluşturulur ve içine test verileri yüklenir.)*

*Geliştirici: Osman Talayhan (Magibu)*
