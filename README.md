# Isı Soğutucu

UART ile haberleşen iki Raspberry Pi tabanlı sıcaklık izleme ve otomatik soğutma projesi.

**Pi-1 (verici)** DHT11 ile sıcaklığı ölçer. Sıcaklık eşik değerini aşınca 28BYJ-48 step motoru çalıştırır ve yeşil LED'i yakar. Sıcaklık eşiğin (histerezis kadar) altına inince motor durur ve LED söner. Her ölçümü UART ile Pi-2'ye gönderir.

**Pi-2 (alıcı)** gelen satırı ayrıştırır, zaman damgasıyla ekrana yazar.

## Dosyalar

| Dosya | Çalıştığı kart | Görev |
|---|---|---|
| `raspi_1.py` | Pi-1 | Sensör okuma, motor/LED kontrolü, UART gönderimi |
| `raspi_2.py` | Pi-2 | UART alma, ayrıştırma, ekrana yazma |
| `requirements.txt` | Pi-1 | Gerekli Python paketleri |

## Malzemeler

- 2 adet Raspberry Pi (Debian 13 "trixie" tabanlı Raspberry Pi OS)
- DHT11 sıcaklık sensörü
- 28BYJ-48 (5 V) step motor + ULN2003 sürücü kartı
- Yeşil LED + 330 Ω direnç
- Breadboard ve jumper kablolar

## Donanım Bağlantıları (Pi-1)

| Bileşen | Fiziksel pin | GPIO |
|---|---|---|
| DHT11 VCC | Pin 1 (3.3 V) | - |
| DHT11 DATA | Pin 7 | GPIO4 |
| DHT11 GND | Pin 6 | - |
| LED (330 Ω ile) | Pin 32 | GPIO12 |
| LED GND | Pin 34 | - |
| ULN2003 IN1 | Pin 11 | GPIO17 |
| ULN2003 IN2 | Pin 12 | GPIO18 |
| ULN2003 IN3 | Pin 13 | GPIO27 |
| ULN2003 IN4 | Pin 15 | GPIO22 |
| ULN2003 + (5 V) | Pin 4 | - |
| ULN2003 - (GND) | Pin 14 | - |
| UART TX | Pin 8 | GPIO14 |
| UART RX | Pin 10 | GPIO15 |
| UART GND | Pin 9 | - |

**Pi-2'de yalnızca UART kabloları bulunur.** Bağlantı çapraz yapılır: Pi-1 TX → Pi-2 RX, Pi-1 RX → Pi-2 TX. İki kartın GND uçları ortaktır.

## Kurulum

### Her iki Pi'de seri port

```bash
sudo raspi-config
```

Interface Options → Serial Port → "login shell" için **Hayır**, "serial hardware" için **Evet**. Ardından:

```bash
sudo reboot
```

### Pi-1

```bash
python3 -m venv --system-site-packages ~/dht-env
source ~/dht-env/bin/activate
pip install -r requirements.txt
```

### Pi-2

```bash
sudo apt install python3-serial
```

## Çalıştırma

Önce Pi-2'de alıcıyı başlatın:

```bash
python3 raspi_2.py
```

Sonra Pi-1'de (sanal ortam etkinken) vericiyi başlatın:

```bash
source ~/dht-env/bin/activate
python3 raspi_1.py
```

Durdurmak için `Ctrl+C`.

## Ayarlar (`raspi_1.py` başı)

| Sabit | Anlamı |
|---|---|
| `ESIK_SICAKLIK` | Motorun çalışacağı sıcaklık eşiği (°C) |
| `HISTEREZIS` | Motorun kapanması için eşiğin kaç °C altına inilmesi gerektiği |
| `OKUMA_ARALIGI` | Okuma aralığı (saniye); DHT11 için en az 2 |
| `ADIM_BEKLEME` | Motor adımları arasındaki bekleme (saniye); küçüldükçe motor hızlanır |

Test için eşik değerini ortam sıcaklığınızın biraz üstüne veya altına çekebilirsiniz.

## UART Mesaj Biçimi

```
SICAKLIK:<değer>,MOTOR:<ACIK|KAPALI>\n
```

9600 baud, 8N1, `/dev/serial0`.

## Bilinen Sorunlar

- `ModuleNotFoundError: No module named 'board'`: Program sistem Python'u ile çalıştırılmıştır. `source ~/dht-env/bin/activate` ile sanal ortamı etkinleştirin.
- "Sensör okunamadı." mesajı DHT11'in geçici okuma hatasıdır; program kendiliğinden bir sonraki turda devam eder.
- DHT11 doğruluğu ±2 °C, çözünürlüğü 1 °C'dir.

