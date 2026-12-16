import serial as s

port = "COM11"  # Pastikan ini sesuai dengan port di Arduino IDE
baudrate = 115200

try:
    ser = s.Serial(port, baudrate, timeout=1)
    print(f"Terhubung ke {port} pada {baudrate} baudrate.")
except Exception as e:
    print(f"Gagal membuka port {port}. Pastikan Serial Monitor Arduino tertutup! Error: {e}")
    exit()

print("\n--- KENDALI ROBOT MANUAL ---")
print("Tekan '1' untuk MAJU")
print("Tekan '2' untuk BELOK KIRI")
print("Tekan '3' untuk BELOK KANAN")
print("Tekan '4' untuk MUNDUR")
print("Tekan '0' untuk STOP")
print("Tekan 'q' untuk KELUAR")

while True:
    cmd = input("Input [1/2/3/4/0/q]: ").strip()
    if cmd in ['1', '2', '3', '4', '0']:
        ser.write(cmd.encode())
        print(f"Kirim: {cmd}")
    elif cmd.lower() == 'q':
        ser.write(b'0')  # Hentikan robot sebelum keluar
        ser.close()
        print("Keluar dari program testing.")
        break
    else:
        print("Perintah tidak dikenal.")