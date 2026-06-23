import socket
import time

# Configuration
ROBOT_IP = "172.17.0.2"  # IP from your VNC URL
PORT = 30003             # Real-time script communication port

def send_urscript(command):
    """Connects to the UR controller and sends a URScript command."""
    try:
        # Create a socket connection
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        print(f"Connecting to UR10e at {ROBOT_IP}:{PORT}...")
        s.connect((ROBOT_IP, PORT))
        
        # URScript commands must end with a newline character
        full_command = command + "\n"
        s.send(full_command.encode('utf-8'))
        print("Command sent successfully.")
        
    except socket.timeout:
        print("Connection timed out. Check if URSim is running and reachable.")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        s.close()

if __name__ == "__main__":
    # Define joint positions in radians [Base, Shoulder, Elbow, Wrist 1, Wrist 2, Wrist 3]
    # Note: 1.57 radians is approximately 90 degrees
    
    # Position 1: A neutral starting pose
    pose_1 = "movej([0.0, -1.57, 1.57, -1.57, -1.57, 0.0], a=1.0, v=0.5)"
    
    # Position 2: Slightly rotated base and shoulder
    pose_2 = "movej([0.5, -1.2, 1.2, -1.57, -1.57, 0.0], a=1.0, v=0.5)"

    print("--- Starting Robot Motion Sequence ---")
    
    # Move to Position 1
    print("Moving to Position 1...")
    send_urscript(pose_1)
    
    # Wait for the robot to finish moving before sending the next command
    time.sleep(5) 
    
    # Move to Position 2
    print("Moving to Position 2...")
    send_urscript(pose_2)
    
    print("--- Motion Sequence Complete ---")
