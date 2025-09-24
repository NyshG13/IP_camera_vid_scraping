import subprocess
import cv2
import numpy as np
import os
import subprocess
import json
from datetime import datetime 

url = "rtsp://admin:123456@192.168.1.16:554/stream1"
use_gpu = False  # Set True if you have NVIDIA GPU with CUDA/NVDEC

# Create screenshots folder
os.makedirs("screenshots", exist_ok=True)

# cmd = [
#     "ffprobe", "-v", "error",
#     "-select_streams", "v:0",
#     "-show_entries", "stream=width,height,r_frame_rate",
#     "-of", "json",
#     url
# ]

# probe = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
# try:
#     info = json.loads(probe.stdout)
#     w = info["streams"][0]["width"]
#     h = info["streams"][0]["height"]
#     rate_str = info["streams"][0]["r_frame_rate"]
#     num, den = map(int, rate_str.split('/'))
#     fps_nominal = num / den if den != 0 else 0
#     print(f"[INFO] Camera resolution: {w}x{h}, nominal FPS: {fps_nominal:.2f}")
# except Exception as e:
#     print("[WARNING] FFprobe failed, using default values:", e)
#     w, h, fps_nominal = 640, 480, 30

w = 720
h = 576 

# FFmpeg command with low-latency options
ffmpeg_cmd = [
    "ffmpeg",
    "-rtsp_transport", "tcp",
]

if use_gpu:
    ffmpeg_cmd += [
        "-hwaccel", "cuda",
        "-hwaccel_output_format", "cuda"
    ]

ffmpeg_cmd += [
    "-i", url,
    "-fflags", "nobuffer",
    "-flags", "low_delay",
    "-f", "rawvideo",
    "-pix_fmt", "bgr24",
    "-vsync", "0",
    "-"
]

# Open subprocess
proc = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.PIPE, bufsize=10**8)

frame_count = 0

# w, h = 640, 480  # set this to your camera’s resolution
while True:
    # Read raw bytes from FFmpeg
    raw_frame = proc.stdout.read(w * h * 3)
    if len(raw_frame) != w * h * 3:
        continue

    frame = np.frombuffer(raw_frame, np.uint8).reshape((h, w, 3))

    cv2.imshow("Low-Latency Camera", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('s'):
        filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
        filepath = os.path.join("screenshots", filename)
        cv2.imwrite(filepath, frame)
        print(f"[INFO] Saved screenshot: {filepath}")

proc.terminate()
cv2.destroyAllWindows()
