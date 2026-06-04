import socket

UDP_IP = "127.0.0.1"
UDP_PORT = 5000

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

print("--- SSVEP BCI Network Simulator ---")
print(f"Target: {UDP_IP}:{UDP_PORT}\n")
print("Instructions: Make sure your Unity scene is in PLAY mode.")
print("Type a frequency (e.g., 6, 10, 12, 15) and press Enter to send it to Unity.")
print("Type 'q' to quit.\n")

while True:
    val = input("Enter frequency to simulate: ").strip()
    if val.lower() == 'q':
        break
    
    if val:
        sock.sendto(val.encode(), (UDP_IP, UDP_PORT))
        print(f"--> Sent '{val}' to Unity! Watch the spheres and the console.")
