import os
import requests
import json
import chromedriver_binary
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
#from webdriver_manager.chrome import ChromeDriverManager
from apscheduler.schedulers.blocking import BlockingScheduler
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

LINE_API = 'https://api.line.me/v2/bot/message/broadcast'
LINE_TOKEN = os.getenv('LINE_TOKEN')

def notify_line(message: str):
    headers = {
        'Authorization': f'Bearer {LINE_TOKEN}',
        'Content-Type': 'application/json'
        }
    payload = {
        "messages":[
            {
                "type": "text",
                "text": message
            }
        ]
    }
    resp = requests.post(LINE_API, headers=headers, data=json.dumps(payload))
    resp.raise_for_status()

def get_driver() -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1280,800')
    
    service = Service(executable_path='C:\\Users\\Yutaro Yoshikawa\\.wdm\\drivers\\chromedriver\\win64\\140.0.7339.185\\chromedriver-win32\\chromedriver.exe') 
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(5)
    return driver

def check_rakuten_books(driver: webdriver.Chrome, url: str, keyword: str) -> bool:
    driver.get(url)
    try:
        #btns = driver.find_elements(By.XPATH, "//button[contains(text(),'買い物かごに入れる')]")
        #btns = driver.find_elements(By.XPATH, "//button[contains(text(),'ご注文できない商品')]")
        #return any(btn.is_enabled() for btn in btns)
        stock_elements = driver.find_elements(By.XPATH, f"//span[@class='status' and contains(text(),'{keyword}')]")
        return len(stock_elements) > 0

    except NoSuchElementException:
        return False

def check_lohaco(driver: webdriver.Chrome, url: str, keyword: str) -> bool:
    driver.get(url)
    # 商品説明のキーワード
    # keyword="Nintendo Switch2"
    # 商品説明が含まれる <a> タグを取得
    product_links = driver.find_elements(By.CSS_SELECTOR, "a.black--text.text-decoration-none")

    # 各商品説明テキストにキーワードが含まれているか判定
    for link in product_links:
        description = link.text.strip()
        if keyword in description:
            print(f"[検出] 商品説明: {description}")
            return True

    return False


def job():
    driver = get_driver()
    targets = [
        ('楽天ブックス①', 'https://books.rakuten.co.jp/rb/18210481/?bkts=1', check_rakuten_books, '在庫あり'),
        ('楽天ブックス②', 'https://books.rakuten.co.jp/rb/18297054/',      check_rakuten_books, '在庫あり'),
        ('LOHACO',  'https://lohaco.yahoo.co.jp/search?p=nintendo%20switch2%20%E6%9C%AC%E4%BD%93', check_lohaco, 'Nintendo Switch2 本体'),
        ('LOHACO', 'https://lohaco.yahoo.co.jp/category/54845/55850/55050/', check_lohaco, 'Nintendo Switch2'),
    ]
    for name, url, checker, keyword in targets:
        try:
            if checker(driver, url, keyword):
                print(f'{name}：検知！ {url}')
                # notify_line(f'{name}：入荷検知！ {url}')
            else :
                print(f'{name}:入荷情報なし')
        except Exception as e:
            print(f'[ERROR] {name} {e}')
    driver.quit()

if __name__ == '__main__':
    
    # notify_line('test API') #test API
    sched = BlockingScheduler()
    sched.add_job(job, 'interval', minutes=1)
    sched.start()