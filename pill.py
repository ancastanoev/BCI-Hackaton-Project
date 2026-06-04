import paramiko
import sys

HOST = "192.168.50.175"
PORT = 22
USERNAME = "er"
PASSWORD = "raspberry"
ROBOT_SCRIPT_PATH = "/home/er/moves.py"

ROBOT_SCRIPT = """
from pymycobot import MyCobot280
import time, sys

mc = MyCobot280("/dev/ttyAMA0", 1000000)
time.sleep(1)
mc.power_on()
time.sleep(2)

SPEED = 15
SAFE_SPEED = 12

SAFE_NEUTRAL  = [0, 0, 0, 0, 0, 0]
INITIAL       = [0.87, 0.52, 0.52, -97.91, -100.0, 15.64]
PILL_DOWN     = [0.08, 91.23, -2.63, -140, 100, -30]
PILL_UP       = [-0.17, -4.3, 0.61, -48.07, -5.8, -103.88]

def move(pos, speed=SPEED, wait=3.0):
    print("Moving to:", pos)
    mc.send_angles(pos, speed)
    time.sleep(wait)

def go_initial():
    # print("Going to SAFE NEUTRAL first...")
    # move(SAFE_NEUTRAL, SAFE_SPEED, 4.0)
    print("Going to INITIAL...")
    move(INITIAL, SAFE_SPEED, 4.0)

def pick_pill():
    print("Starting PICK A PILL scenario...")
    go_initial()
    time.sleep(1.0)
    print("Going down to pick position...")
    move(PILL_DOWN, SAFE_SPEED, 3.0)
    print("Waiting 2 seconds for pill to be placed...")
    time.sleep(3.0)
    print("Going up to present position...")
    move(PILL_UP, SAFE_SPEED, 3.0)
    print("Waiting 2 seconds for user to take the pill...")
    time.sleep(4.0)
    print("Returning to INITIAL...")
    go_initial()
    print("PICK A PILL complete.")

pick_pill()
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

def run_command(client, command):
    _, stdout, stderr = client.exec_command(command)
    out, err = stdout.read().decode(), stderr.read().decode()
    if out:
        print(out)
    if err:
        print(f"Robot Error: {err}")

if __name__ == "__main__":
    ssh = connect(HOST, PORT, USERNAME, PASSWORD)
    upload_script(ssh, ROBOT_SCRIPT, ROBOT_SCRIPT_PATH)
    print("Starting PICK A PILL scenario...")
    run_command(ssh, f"python3 {ROBOT_SCRIPT_PATH}")
    ssh.close()
