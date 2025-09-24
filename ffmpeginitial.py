import subprocess
import cv2
import numpy as np

# FFmpeg command with low-latency options
cmd = [
    "ffmpeg",
    "-hwaccel", "cuda",
    "-hwaccel_output_format", "cuda",
    "-rtsp_transport", "udp",
    "-i", "rtsp://admin:123456@192.168.1.16:554/stream1",
    "-fflags", "nobuffer",
    "-probesize", "32",          # Smaller probesize for faster stream detection
    "-analyzeduration", "100",   # Smaller analyzeduration
    "-syncprc", "1",
    "-flags", "low_delay",
    "-f", "rawvideo",
    "-pix_fmt", "bgr24",
    "-vsync", "0",
    "-"
]

# Open subprocess
proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10**8)

w, h = 720, 576 
while True:
    raw_frame = proc.stdout.read(w * h * 3)
    if len(raw_frame) != w * h * 3:
        continue

    frame = np.frombuffer(raw_frame, np.uint8).reshape((h, w, 3))

    cv2.imshow("Low-Latency Camera", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

proc.terminate()
cv2.destroyAllWindows()
