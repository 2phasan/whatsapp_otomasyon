
import os
import time
import random
import subprocess
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from urllib.parse import quote


def get_chrome_version():
    """Windows'ta yüklü Chrome sürümünü döndürür."""
    try:
        # Chrome sürümünü registry'den oku
        process = subprocess.Popen(
            r'reg query "HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon" /v version',
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
        )
        output = process.communicate()[0]
        version = [x for x in output.split() if x.count(".") == 3][0]
        return version
    except Exception:
        return None

def get_chrome_path():
    """Chrome'un sistemdeki kurulu yolunu bulur."""
    possible_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        rf"C:\Users\{os.getlogin()}\AppData\Local\Google\Chrome\Application\chrome.exe"
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return path
    return None


print("🧩 Google Chrome sürümü kontrol ediliyor...")
chrome_version = get_chrome_version()
if chrome_version:
    print(f"✅ Bulunan Chrome sürümü: {chrome_version}")
else:
    print("❌ Chrome sürümü okunamadı! Chrome kurulu mu kontrol et.")
    time.sleep(3)
    exit()

print("🧠 ChromeDriver sürümü eşleştiriliyor...")
chromedriver_autoinstaller.install()  # doğru sürümü otomatik indirir


USE_PERSISTENT_PROFILE = False
USER_DATA_DIR = r"C:\Users\ACER\whatsapp_chrome_profile"
HEADLESS = False
MIN_WAIT = 4
MAX_WAIT = 8
RETRY_ON_FAIL = 2

def read_numbers(path="numbers.txt"):
    nums = []
    if not os.path.exists(path):
        print("❌ numbers.txt bulunamadı.")
        return nums

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            s = s.replace(" ", "").replace("(", "").replace(")", "").replace("-", "").replace("+", "")
            # Otomatik 90 ekleme
            if s.startswith("0"):
                s = "9" + s
            elif s.startswith("5"):
                s = "90" + s
            elif not s.startswith("90"):
                print(f"⚠️ Geçersiz numara formatı: {s}")
                continue
            nums.append(s)

  
    with open("numbers_cleaned.txt", "w", encoding="utf-8") as f:
        for n in nums:
            f.write(n + "\n")

    print(f"✅ {len(nums)} numara düzenlendi (numbers_cleaned.txt).")
    return nums

def read_message(path="message.txt"):
    if not os.path.exists(path):
        print("❌ message.txt bulunamadı.")
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def start_driver():
    opts = Options()
    if HEADLESS:
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--remote-debugging-port=9222")
    opts.add_argument("--window-size=1200,900")
    opts.add_argument("--disable-blink-features=AutomationControlled")

    if USE_PERSISTENT_PROFILE:
        opts.add_argument(f"--user-data-dir={USER_DATA_DIR}")

    chrome_path = get_chrome_path()
    if not chrome_path:
        print("❌ Chrome yürütülebilir dosyası bulunamadı!")
        return None
    opts.binary_location = chrome_path

    print(f"🪟 Chrome yolu: {chrome_path}")
    try:
        driver = webdriver.Chrome(options=opts)
        return driver
    except Exception as e:
        print(f"🚫 Chrome başlatılamadı: {e}")
        return None

def send_message_to_number(driver, number, message):
    encoded = quote(message)
    url = f"https://web.whatsapp.com/send?phone={number}&text={encoded}"
    driver.get(url)
    print(f"➡️ {number} numarasına bağlanılıyor...")
    time.sleep(6)
    for _ in range(30):
        try:
            input_box = driver.find_element(By.XPATH, "//div[@contenteditable='true'][@data-tab='10']")
            input_box.send_keys(Keys.ENTER)
            print(f"✅ Mesaj gönderildi: {number}")
            return True
        except Exception:
            time.sleep(1)
    print(f"⚠️ Mesaj gönderilemedi: {number}")
    return False

def main():
    numbers = read_numbers("numbers.txt")
    if not numbers:
        print("❌ Gönderilecek numara bulunamadı.")
        return
    message = read_message("message.txt")
    if not message:
        print("❌ message.txt boş veya bulunamadı.")
        return

    print("🔄 Chrome başlatılıyor...")
    driver = start_driver()
    if not driver:
        print("❌ Chrome başlatılamadı.")
        return

    print("🌐 WhatsApp Web açılıyor...")
    driver.get("https://web.whatsapp.com")
    time.sleep(10)
    print("📱 QR kodu tara ve oturumu aç...")

    for idx, num in enumerate(numbers, start=1):
        success = False
        for attempt in range(RETRY_ON_FAIL + 1):
            print(f"\n[{idx}/{len(numbers)}] Deneme {attempt+1} → {num}")
            try:
                if send_message_to_number(driver, num, message):
                    success = True
                    break
            except Exception as ex:
                print(f"❌ Hata ({num}): {ex}")
            time.sleep(2)
        if not success:
            print(f"🚫 Başarısız: {num}")
        wait = random.uniform(MIN_WAIT, MAX_WAIT)
        print(f"⏳ Sonraki numaraya geçiliyor ({wait:.1f} sn)...")
        time.sleep(wait)

    print("\n🎉 Tüm mesajlar gönderildi.")
    print("Tarayıcı açık kalacak; istersen manuel kapatabilirsin.")

if __name__ == "__main__":
    main()
