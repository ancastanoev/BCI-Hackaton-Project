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
SCRATCH_SPEED = 8

SAFE_NEUTRAL = [0, 0, 0, 0, 0, 0]
INITIAL      = [0.87, 0.52, 0.52, -97.91, -100.0, 15.64]
SCRATCH_A    = [-14.23, 95.18, -94.39, -127.08, -65.03, -17.05]
SCRATCH_B    = [-14.06, 94.83, -94.39, -87.18, -66.0, -18.19]

def move(pos, speed=SPEED, wait=3.0):
    print("Moving to:", pos)
    mc.send_angles(pos, speed)
    time.sleep(wait)

def go_initial():
    # print("Going to SAFE NEUTRAL first...")
    # move(SAFE_NEUTRAL, SAFE_SPEED, 4.0)
    print("Going to INITIAL...")
    move(INITIAL, SAFE_SPEED, 4.0)

def scratch():
    print("Starting SCRATCH scenario...")
    go_initial()
    time.sleep(1.0)
    print("Moving to scratch position...")
    move(SCRATCH_A, SAFE_SPEED, 3.0)
    print("Scratching...")
    for i in range(3):
        print(f"Scratch {i+1}/3...")
        move(SCRATCH_B, SCRATCH_SPEED, 1.5)
        move(SCRATCH_A, SCRATCH_SPEED, 1.5)
    print("Returning to INITIAL...")
    go_initial()
    print("SCRATCH complete.")

scratch()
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
    print("Starting SCRATCH scenario...")
    run_command(ssh, f"python3 {ROBOT_SCRIPT_PATH}")
    ssh.close()
