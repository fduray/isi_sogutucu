import threading
from time import sleep
from gpiozero import PWMLED, OutputDevice
import board
import adafruit_dht
import serial

# ---- Ayarlar ----
ESIK_SICAKLIK = 30.0     # °C - test için ortam sıcaklığınızın 1-2 derece üstüne çekin
HISTEREZIS = 1.0         # motor/LED'in sürekli aç-kapa yapmasını önler
OKUMA_ARALIGI = 2        # saniye (DHT11 en fazla 2 sn'de bir okunabilir)
ADIM_BEKLEME = 0.002     # saniye - küçültürseniz motor hızlanır (0.001 altına inmeyin)

# ---- Donanım ----
led = PWMLED(12)
sensor = adafruit_dht.DHT11(board.D4)
uart = serial.Serial("/dev/serial0", baudrate=9600, timeout=1)

# ULN2003: IN1, IN2, IN3, IN4 -> GPIO17, GPIO18, GPIO27, GPIO22
bobinler = [OutputDevice(pin) for pin in (17, 18, 27, 22)]

TAM_ADIM = [
    (1, 1, 0, 0),
    (0, 1, 1, 0),
    (0, 0, 1, 1),
    (1, 0, 0, 1),
]

motor_calissin = threading.Event()
program_calisiyor = threading.Event()
program_calisiyor.set()


def motor_dongusu():
    """Ayrı bir thread'de çalışır; sensör beklerken motor durmaz."""
    adim = 0
    while program_calisiyor.is_set():
        if motor_calissin.is_set():
            for bobin, deger in zip(bobinler, TAM_ADIM[adim]):
                bobin.value = deger
            adim = (adim + 1) % len(TAM_ADIM)
            sleep(ADIM_BEKLEME)
        else:
            for bobin in bobinler:
                bobin.off()          # durunca bobinler ısınmasın
            sleep(0.1)
    for bobin in bobinler:
        bobin.off()


motor_thread = threading.Thread(target=motor_dongusu, daemon=True)
motor_thread.start()

try:
    while True:
        try:
            sicaklik = sensor.temperature

            if sicaklik is not None:
                if sicaklik > ESIK_SICAKLIK:
                    motor_calissin.set()
                    led.on()
                elif sicaklik < ESIK_SICAKLIK - HISTEREZIS:
                    motor_calissin.clear()
                    led.off()

                durum = "ACIK" if motor_calissin.is_set() else "KAPALI"
                mesaj = f"SICAKLIK:{sicaklik},MOTOR:{durum}\n"
                uart.write(mesaj.encode())
                print("Gönderildi:", mesaj.strip())

        except RuntimeError:
            print("Sensör okunamadı.")

        sleep(OKUMA_ARALIGI)

except KeyboardInterrupt:
    print("\nProgram durduruldu.")

finally:
    motor_calissin.clear()
    program_calisiyor.clear()
    motor_thread.join(timeout=2)
    led.off()
    led.close()
    for bobin in bobinler:
        bobin.close()
    uart.close()
