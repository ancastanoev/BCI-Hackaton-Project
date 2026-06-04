import socket
import select
import sys

# Common ports used by BCI applications
PORTS_TO_CHECK = [5000, 5001, 1000, 1001, 22, 8000, 9000]

print("=== Unicorn Studio UDP Signal Tracker ===")
print("Listening for incoming BCI signals on common ports...")

sockets = []
for port in PORTS_TO_CHECK:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(('0.0.0.0', port))
        sock.setblocking(False)
        sockets.append(sock)
        print(f"[*] Listening on Port {port}")
    except OSError:
        print(f"[!] Could not bind to Port {port} (Might be in use by Unity!)")

if not sockets:
    print("Could not bind to any ports. Exiting.")
    sys.exit()

print("\nWaiting for data... (Stare at a flashing sphere in Unicorn Studio!)")
print("Press Ctrl+C to stop.\n")

try:
    while True:
        readable, _, _ = select.select(sockets, [], [], 1.0)
        for s in readable:
            data, addr = s.recvfrom(1024)
            print(f">>> [SUCCESS] Received data on Port {s.getsockname()[1]} from {addr}:")
            print(f"    Raw bytes: {data}")
            try:
                print(f"    Text: {data.decode('utf-8')}")
            except Exception:
                pass
except KeyboardInterrupt:
    print("\nTracker stopped.")
