import serial as s
from ultralytics import YOLO
import cv2
import math
import time

# Sesuaikan port COM sesuai yang muncul di Device Manager
port = "COM5"
baudrate = 115200

try:
    ser = s.Serial(port, baudrate, timeout=1)
    time.sleep(2)  # Jeda sinkronisasi awal ESP32
    print(f"Terhubung ke {port} pada {baudrate} baudrate.")
except Exception as e:
    print(f"Gagal membuka port {port}: {e}")
    exit()

# Inisialisasi webcam laptop
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

# Load model hasil training (pastikan file best.pt ada di folder yang sama)
model = YOLO("best.pt")
classNames = model.names

last_command = None
system_active = False  # Default OFF saat pertama kali dijalankan
btn_coords = (490, 8, 630, 47)  # Koordinat area klik tombol ON/OFF

def handle_mouse(event, x, y, flags, param):
    global system_active
    if event == cv2.EVENT_LBUTTONDOWN:
        x1, y1, x2, y2 = btn_coords
        if x1 <= x <= x2 and y1 <= y <= y2:
            system_active = not system_active

window_name = 'Robot Pendeteksi Cahaya'
cv2.namedWindow(window_name)
cv2.setMouseCallback(window_name, handle_mouse)

while True:
    success, img = cap.read()
    if not success:
        print("Gagal membaca frame dari webcam.")
        break

    h, w, _ = img.shape
    btn_coords = (w - 145, 8, w - 10, 47)

    results = model(img, stream=True, verbose=False)

    detected_near = False
    detected_far = False

    for r in results:
        boxes = r.boxes
        for box in boxes:
            confidence = math.ceil((box.conf[0] * 100)) / 100
            
            # Ambang batas keyakinan 45%
            if confidence > 0.45:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cls = int(box.cls[0])
                label = classNames[cls].lower()

                # Gambar kotak deteksi di layar
                cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
                cv2.putText(img, f"{label} ({confidence})", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)

                if label in ("senter_deket", "senter_dekat"):
                    detected_near = True
                elif label == "senter_jauh":
                    detected_far = True

    # Logika kendali berdasarkan status tombol ON/OFF
    if not system_active:
        current_command = b'0'
        status_text = "SISTEM OFF (STANDBY)"
        banner_color = (180, 180, 180)  # Abu-abu
        btn_color = (0, 0, 210)         # Merah
        btn_label = "STATUS: OFF"
    else:
        btn_color = (0, 170, 0)         # Hijau
        btn_label = "STATUS: ON"

        if detected_near:
            current_command = b'0'
            status_text = "SENTER DEKAT: BERHENTI"
            banner_color = (0, 0, 255)      # Merah
        elif detected_far:
            current_command = b'6'
            status_text = "SENTER JAUH: JALAN PELAN"
            banner_color = (0, 215, 255)    # Kuning
        else:
            current_command = b'1'
            status_text = "NORMAL: MAJU CEPAT"
            banner_color = (0, 220, 0)      # Hijau

    # Kirim perintah ke ESP32 hanya saat status berubah
    if current_command != last_command:
        ser.write(current_command)
        last_command = current_command
        print(f"Kirim ke ESP32: {current_command.decode()} | {status_text}")

    # Banner status bagian atas
    cv2.rectangle(img, (0, 0), (w, 55), (0, 0, 0), -1)
    cv2.putText(img, status_text, (12, 36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.72, banner_color, 2)

    # Gambar tombol ON/OFF di pojok kanan atas
    bx1, by1, bx2, by2 = btn_coords
    cv2.rectangle(img, (bx1, by1), (bx2, by2), btn_color, -1)
    cv2.rectangle(img, (bx1, by1), (bx2, by2), (255, 255, 255), 2)
    cv2.putText(img, btn_label, (bx1 + 12, by1 + 26),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

    # Petunjuk singkat di bagian bawah layar
    cv2.rectangle(img, (0, h - 28), (w, h), (0, 0, 0), -1)
    cv2.putText(img, "Klik tombol STATUS (atau tekan SPASI) untuk ON/OFF | Q: Keluar",
                (12, h - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (220, 220, 220), 1)

    cv2.imshow(window_name, img)

    key = cv2.waitKey(1) & 0xFF
    if key == ord(' '):  # Pintasan keyboard SPASI untuk ON/OFF
        system_active = not system_active
    elif key == ord('q'):
        ser.write(b'0')
        print("Program selesai. Robot berhenti.")
        break

cap.release()
cv2.destroyAllWindows()
ser.close()