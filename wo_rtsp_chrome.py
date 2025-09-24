from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time

USERNAME = "admin"
PASSWORD = "123456"

# Chrome options
options = Options()
# Comment out headless if you want to see the video feed
# options.add_argument("--headless")
options.add_argument("--start-maximized")

# Initialize Chrome driver
driver = webdriver.Chrome(service=Service(), options=options)

try:
    # Open the camera page
    driver.get("http://192.168.1.16/")
    time.sleep(2)

    # Fill username and password
    driver.find_element(By.ID, "input-11").send_keys(USERNAME)
    driver.find_element(By.ID, "input-14").send_keys(PASSWORD)

    # Click login
    driver.find_element(By.XPATH, "//button[.//span[text()='Login']]").click()
    print("Attempted login.")
    time.sleep(3)

    input("Press Enter when you want to take a screenshot...")
    driver.save_screenshot("screenshot.png")
    print("Screenshot saved as screenshot.png")

finally:
    driver.quit()
