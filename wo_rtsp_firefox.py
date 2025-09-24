from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
import time

# Replace these with your login credentials
USERNAME = "admin"
PASSWORD = "123456"

# Firefox options
options = Options()
# Set path to Firefox binary if Selenium cannot find it
options.binary_location = "/usr/bin/firefox" 
# options.headless = True  # run in headless mode (no GUI needed)

# Initialize the driver
driver = webdriver.Firefox(options=options)

try:
    # Open the camera login page
    driver.get("http://192.168.1.16/")
    time.sleep(2)  # wait for page to load

    # Fill username and password
    driver.find_element(By.ID, "input-11").send_keys(USERNAME)
    driver.find_element(By.ID, "input-14").send_keys(PASSWORD)

    # Click the login button
    driver.find_element(By.XPATH, "//button[.//span[text()='Login']]").click()
    print("Attempted login.")
    time.sleep(3)  # wait for login to complete

    # Take a screenshot
    driver.save_screenshot("screenshot.png")
    print("Screenshot saved as screenshot.png")

finally:
    driver.quit()
