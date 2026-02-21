import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
import os
from dotenv import load_dotenv

load_dotenv()

def main():
    twitter = InternetSpeedTwitterBot()
    
    internet_download, internet_upload = twitter.get_internet_speed()
    
    twitter.tweet_at_provider(internet_download, internet_upload)


class InternetSpeedTwitterBot:
    def __init__(self):
       options = webdriver.ChromeOptions()
       options.add_experimental_option("detach", True)
       options.add_argument("--disable-blink-features=AutomationControlled")
       options.add_experimental_option("excludeSwitches", ["enable-automation"])
       self.driver = webdriver.Chrome(options=options)
       self.wait = WebDriverWait(self.driver, 10)
       
    def get_internet_speed(self):
        self.driver.get("https://www.speedtest.net/")
        
        cookie_button = self.wait.until(ec.element_to_be_clickable((By.CSS_SELECTOR, "#onetrust-reject-all-handler")))
        cookie_button.click()
        start_button = self.driver.find_element(By.CSS_SELECTOR, value="div.start-button a")
        start_button.click()
        time.sleep(50)
        ad_button = self.wait.until(ec.element_to_be_clickable((By.CSS_SELECTOR, ".modal.modal-in-place.notification.prompt-modal a.notification-dismiss.close-btn")))
        ad_button.click()
        
        self.wait.until(ec.presence_of_element_located((By.CSS_SELECTOR, "span.result-data-large.number.result-data-value.download-speed")))
        download_speed = self.driver.find_element(By.CSS_SELECTOR, value="span.result-data-large.number.result-data-value.download-speed").text
        upload_speed = self.driver.find_element(By.CSS_SELECTOR, value="span.result-data-large.number.result-data-value.upload-speed").text
        print(download_speed)
        print(upload_speed)
        return download_speed, upload_speed
        
    
    def tweet_at_provider(self, download_speed, upload_speed):
        PROMISED_DOWN = 160
        PROMISED_UP = 70
        TWITTER_EMAIL = os.environ.get("TWITTER_EMAIL")
        TWITTER_PASSWORD = os.environ.get("TWITTER_PASSWORD")
        AUTH_TOKEN_COOKIE = os.environ.get("AUTH_TOKEN_COOKIE")
        if float(download_speed) >= PROMISED_DOWN and float(upload_speed) >= PROMISED_UP:
            print("Internet speed is good, no need to tweet.")
            return
        self.driver.get("https://x.com")
        self.driver.add_cookie({"name": "auth_token", "value": AUTH_TOKEN_COOKIE, "domain": ".x.com"})
        self.driver.refresh()
        cookies = self.wait.until(ec.element_to_be_clickable((By.XPATH, "//span[text()='Refuse non-essential cookies']/ancestor::button")))
        cookies.click()
        post_button = self.wait.until(ec.element_to_be_clickable((By.XPATH, "//a[@aria-label='Post']")))
        post_button.click()
        text_area = self.wait.until(ec.presence_of_element_located((By.XPATH, "//*[@id='layers']/div[2]/div/div/div/div/div/div[2]/div[2]/div/div/div/div[3]/div[2]/div[1]/div/div/div/div[1]/div[2]/div/div/div/div/div/div/div/div/div/div/div/div/div[1]/div/div/div/div/div/div[2]/div/div/div/div/span")))
        text_area.send_keys(f"Hey Internet Provider, why is my internet speed {download_speed}down/{upload_speed}up when I pay for {PROMISED_DOWN}down/{PROMISED_UP}up?")
        send_post = self.wait.until(ec.element_to_be_clickable((By.XPATH, "//span[text()='Post']/ancestor::button")))
        send_post.click()


main()