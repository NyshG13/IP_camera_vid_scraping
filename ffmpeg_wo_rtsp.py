import subprocess
import cv2
import numpy as np
import time
from selenium import webdriver
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from pyvirtualdisplay import Display


# --- Configuration ---
CAMERA_URL = "http://192.168.1.16/" 
USERNAME = "admin"
PASSWORD = "123456"

# Define the region to capture (e.g., of the video player within the browser)
# You'll need to determine these values by inspecting the browser or trial and error.
# These are relative to the browser window's top-left corner.
# For initial testing, you might capture the whole browser window, then refine.
CAPTURE_X_OFFSET = 0 # X coordinate from top-left of the display
CAPTURE_Y_OFFSET = 50  # Y coordinate from top-left of the display
CAPTURE_WIDTH = 1920    # Expected width of the video stream
CAPTURE_HEIGHT = 1000  # Expected height of the video stream

# --- Start Xvfb virtual display ---
display = Display(visible=0, size=(1920, 1080)) # Create a 1920x1080 virtual display
display.start()
print("Xvfb virtual display started.")
# Set DISPLAY environment variable for Selenium and FFmpeg
# In some environments, this might be automatically handled, but good to be explicit.
# os.environ['DISPLAY'] = f':{display.display}' # This is often already set by pyvirtualdisplay

# --- Start Selenium to open browser and navigate ---
print("Starting browser with Selenium...")
options = FirefoxOptions()
options.headless = False  # Set True if you want headless (Xvfb already makes it invisible)

# Adjust window size so captured region fits
options.set_preference("browser.window.width", CAPTURE_WIDTH + CAPTURE_X_OFFSET * 2)
options.set_preference("browser.window.height", CAPTURE_HEIGHT + CAPTURE_Y_OFFSET * 2)

# Path to geckodriver (adjust if needed)
service = FirefoxService("/snap/bin/geckodriver")

driver = webdriver.Firefox(service=service, options=options)


try:
    driver.get(CAMERA_URL)
    print(f"Navigated to {CAMERA_URL}")

    # --- IMPORTANT: Implement login and wait for video to load ---
    # This part is highly specific to your camera's web interface.
    # Example (replace with actual element IDs/names from your camera's HTML):
    try:
        driver.find_element(By.ID, "input-11").send_keys(USERNAME)
        driver.find_element(By.ID, "input-14").send_keys(PASSWORD)
        driver.find_element(By.XPATH, "//button[.//span[text()='Login']]").click()
        print("Attempted login.")
    except:
        print("No login elements found, or already logged in.")

    # Give the page time to load and the video to start playing
    time.sleep(5) # Adjust as needed based on your camera's load time
    print("Browser page loaded and waiting for video.")

    # --- OPTIONAL: Get video element dimensions if dynamic ---
    # If the video player element has a specific ID or class, you can get its position:
    # try:
    #     video_element = driver.find_element(By.ID, "video_player_id") # Replace with actual ID
    #     location = video_element.location
    #     size = video_element.size
    #     CAPTURE_X_OFFSET = location['x']
    #     CAPTURE_Y_OFFSET = location['y']
    #     CAPTURE_WIDTH = size['width']
    #     CAPTURE_HEIGHT = size['height']
    #     print(f"Dynamically detected video element at {location}, size {size}")
    # except Exception as e:
    #     print(f"Could not find video element dynamically: {e}. Using predefined capture area.")


    # --- FFmpeg Command for X11 grab ---
    # The 'DISPLAY' environment variable must be set correctly for FFmpeg to find Xvfb.
    ffmpeg_cmd = [
        "ffmpeg",
        "-f", "x11grab",         # Input format: X11 grab
        "-framerate", "30",      # Capture at 30 FPS (adjust to match camera if known)
        "-video_size", f"{CAPTURE_WIDTH}x{CAPTURE_HEIGHT}", # Size of the region to capture
        # "-i", f":{display.display}.0+{CAPTURE_X_OFFSET},{CAPTURE_Y_OFFSET}", # Capture from virtual display
        "-i", f":{display.display}.0+0,0",  #-> :0.0" is the display, +X,Y are the offsets from the display's top-left
        "-fflags", "nobuffer",
        "-flags", "low_delay",
        "-probesize", "32",
        "-analyzeduration", "100",
        "-syncprc", "1",
        "-f", "rawvideo",
        "-pix_fmt", "bgr24",
        "-vsync", "0",
        "-"
    ]

    print(f"FFmpeg command: {' '.join(ffmpeg_cmd)}")
    proc = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=10**8)

    # --- Dynamic resolution parsing from FFmpeg (less critical here as we define it) ---
    # Still good for robust logging
    w, h = CAPTURE_WIDTH, CAPTURE_HEIGHT
    frame_size = w * h * 3

    print(f"Starting video display from screen capture with resolution {w}x{h}")

    while True:
        raw_frame = proc.stdout.read(frame_size)

        if not raw_frame:
            print("No more data from FFmpeg or stream ended.")
            break

        if len(raw_frame) != frame_size:
            print(f"Warning: Incomplete frame received. Expected {frame_size} bytes, got {len(raw_frame)}.")
            continue

        frame = np.frombuffer(raw_frame, np.uint8).reshape((h, w, 3))
        cv2.imshow("Browser Scraped Feed", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except Exception as e:
    print(f"An unexpected error occurred: {e}")
    # Print FFmpeg stderr if available for debugging
    # if 'proc' in locals() and proc.poll() is not None:
    #     stderr_output = proc.stderr.read().decode('utf-8', errors='ignore')
    #     print(f"FFmpeg stderr output:\n{stderr_output}")

finally:
    print("Cleaning up resources...")
    if 'driver' in locals():
        driver.quit()
        print("Browser closed.")
    if 'proc' in locals() and proc.poll() is None: # Only terminate if still running
        proc.terminate()
        proc.wait(timeout=2)
        print("FFmpeg process terminated.")
    if 'display' in locals() and display.is_alive():
        display.stop()
        print("Xvfb virtual display stopped.")
    cv2.destroyAllWindows()
    print("Resources cleaned up.")