import serial as s
from ultralytics import YOLO
import cv2
import math

port = "COM11"
baudrate = 115200

try:
    ser = s.Serial(port, baudrate, timeout=1)
    print(f"Terhubung ke {port} pada {baudrate} baudrate.")
except Exception as e:
    print(f"Gagal membuka port {port}. Pastikan program py1.py sudah dimatikan! Error: {e}")
    exit()

# Inisialisasi webcam
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

# Load model YOLOv8 (Otomatis mendownload jika belum ada)
print("Memuat model YOLOv8...")
model = YOLO("yolov8n.pt")
classNames = model.names

print("Kamera aktif. Tekan 'q' pada jendela video untuk keluar.")

while True:
    success, img = cap.read()
    if not success:
        print("Gagal membaca kamera.")
        break

    results = model(img, stream=True)

    for r in results:
        boxes = r.boxes
        for box in boxes:
            # Koordinat bounding box
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 255), 3)

            # Confidence score
            confidence = math.ceil((box.conf[0] * 100)) / 100
            cls = int(box.cls[0])

            # Tampilkan label di layar
            cv2.putText(img, f"{classNames[cls]} {confidence}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            if confidence > 0.70:
                ser.write(b'0')
            else:
                ser.write(b'1')

    cv2.imshow('Robot Vision YOLOv8', img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        ser.write(b'0')  # Hentikan robot
        ser.close()
        break

cap.release()
cv2.destroyAllWindows()