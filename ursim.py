import socket
import subprocess
import time
import cv2
import numpy as np
import pyrealsense2 as rs

# Configuration
ROBOT_IP = "172.17.0.2"
PORT = 30003
IMAGE_NAME = "realsense_capture.jpg"

def capture_image(filename):
    """Captures a color image from the Intel RealSense camera."""
    print("Initializing RealSense camera...")
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

    try:
        pipeline.start(config)

        # Allow camera to stabilize (auto-exposure settling)
        for _ in range(30):
            pipeline.wait_for_frames()

        frames = pipeline.wait_for_frames()
        color_frame = frames.get_color_frame()

        if not color_frame:
            print("Error: Could not get color frame from RealSense.")
            return False

        image = np.asanyarray(color_frame.get_data())
        cv2.imwrite(filename, image)
        print(f"Image captured and saved as {filename}")
        return True
    except Exception as e:
        print(f"RealSense error: {e}")
        return False
    finally:
        pipeline.stop()

URSIM_IMAGE = "universalrobots/ursim"
REMOTE_DIR = "/ursim/programs"

def find_ursim_container():
    result = subprocess.run(
        ["docker", "ps", "--format", "{{.ID}}\t{{.Image}}"],
        capture_output=True, text=True
    )
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and URSIM_IMAGE in parts[1]:
            return parts[0]
    return None

def upload_to_polyscope(local_file, remote_file):
    """Copies the image into the running URSim container via docker cp."""
    container_id = find_ursim_container()
    if not container_id:
        print("Upload failed: no running URSim container found.")
        return False
    try:
        dest = f"{container_id}:{REMOTE_DIR}/{remote_file}"
        subprocess.run(["docker", "cp", local_file, dest], check=True)
        print(f"Uploaded {remote_file} -> container:{REMOTE_DIR}/")
        return True
    except subprocess.CalledProcessError as e:
        print(f"docker cp failed: {e}")
        return False

def send_urscript(command):
    """Connects to the UR controller and sends a movement command."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((ROBOT_IP, PORT))
        s.send((command + "\n").encode('utf-8'))
        print("Movement command sent.")
    except Exception as e:
        print(f"Socket error: {e}")
    finally:
        s.close()

if __name__ == "__main__":
    # 1. Capture the live image
    if capture_image(IMAGE_NAME):
        # 2. Upload it to the robot
        if upload_to_polyscope(IMAGE_NAME, IMAGE_NAME):
            
            # 3. Trigger a movement sequence once the image is ready
            print("--- Starting Robot Motion Sequence ---")
            pose_1 = "movej([0.0, -1.57, 1.57, -1.57, -1.57, 0.0], a=1.0, v=0.5)"
            send_urscript(pose_1)
