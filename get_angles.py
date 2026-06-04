import paramiko
import sys
import time

HOST = "192.168.50.175"
PORT = 22
USERNAME = "er"
PASSWORD = "raspberry"
ROBOT_SCRIPT_PATH = "/home/er/stream_angles.py"

ROBOT_SCRIPT = """
from pymycobot import MyCobot280
import time
import sys

mc = MyCobot280("/dev/ttyAMA0", 1000000)
time.sleep(1)
mc.power_on()
time.sleep(2)

mc.release_all_servos()

labels = ["J1", "J2", "J3", "J4", "J5", "J6"]

print("Robot servos released. Move the arm freely.")
print("Press Ctrl+C to stop.\\n")
sys.stdout.flush()

try:
    while True:
        angles = mc.get_angles()
        if angles and len(angles) == 6:
            line = "  ".join(f"{l}: {a:8.2f}" for l, a in zip(labels, angles))
            raw  = "[" + ", ".join(f"{a:.2f}" for a in angles) + "]"
            print(f"\\r{line}    RAW: {raw}", end="", flush=True)
        else:
            print("\\r[waiting for data...]", end="", flush=True)
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\\n\\nStopped.")
    sys.stdout.flush()
"""


def connect(host, port, username, password):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(host, port=port, username=username, password=password, timeout=10)
        return client
    except Exception as e:
        print(f"Connection Error: {e}")
        sys.exit(1)


def upload_script(client, content, remote_path):
    sftp = client.open_sftp()
    with sftp.file(remote_path, "w") as f:
        f.write(content)
    sftp.close()


def stream_output(client, command):
    transport = client.get_transport()
    channel = transport.open_session()
    channel.get_pty()                  # allocate a PTY so Ctrl+C propagates
    channel.exec_command(command)

    try:
        while True:
            if channel.recv_ready():
                chunk = channel.recv(4096).decode(errors="replace")
                print(chunk, end="", flush=True)
            if channel.exit_status_ready():
                # drain any remaining output
                while channel.recv_ready():
                    print(channel.recv(4096).decode(errors="replace"), end="", flush=True)
                break
            time.sleep(0.05)
    except KeyboardInterrupt:
        print("\n\n[Local Ctrl+C] Sending interrupt to robot...")
        channel.send("\x03")           # send Ctrl+C to the remote PTY
        time.sleep(1)
        while channel.recv_ready():
            print(channel.recv(4096).decode(errors="replace"), end="", flush=True)
    finally:
        channel.close()


if __name__ == "__main__":
    print("Connecting to robot...")
    ssh = connect(HOST, PORT, USERNAME, PASSWORD)
    upload_script(ssh, ROBOT_SCRIPT, ROBOT_SCRIPT_PATH)
    print("Starting live angle stream. Press Ctrl+C to stop.\n")
    stream_output(ssh, f"python3 {ROBOT_SCRIPT_PATH}")
    ssh.close()
    print("Connection closed.")