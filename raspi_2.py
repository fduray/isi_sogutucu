import csv
import time
import serial

uart = serial.Serial("/dev/serial0", baudrate=9600, timeout=5)

print("Veri bekleniyor... (Çıkmak için Ctrl+C)")

with open("sicaklik_kayit.csv", "a", newline="") as dosya:
    yazici = csv.writer(dosya)

    try:
        while True:
            satir = uart.readline().decode(errors="ignore").strip()

            if not satir:
                print("Veri gelmiyor, bağlantıyı kontrol edin...")
                continue

            try:
                parcalar = dict(p.split(":") for p in satir.split(","))
                sicaklik = float(parcalar["SICAKLIK"])
                motor_durumu = parcalar["MOTOR"]
            except (ValueError, KeyError):
                print("Bozuk veri:", satir)
                continue

            zaman = time.strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{zaman}] Sıcaklık: {sicaklik} °C | Motor: {motor_durumu}")

            yazici.writerow([zaman, sicaklik, motor_durumu])
            dosya.flush()

    except KeyboardInterrupt:
        print("\nProgram durduruldu.")

    finally:
        uart.close()
