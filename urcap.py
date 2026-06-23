from ftplib import FTP

ROBOT_IP = "172.17.0.2"
# Replace with the actual path/name of your downloaded camera/browser URCap file
NEW_URCAP_FILE = "camera_extension_v2.0.urcap" 

print(f"Connecting via FTP to upload new URCap...")
ftp = FTP(ROBOT_IP)
ftp.login(user="root", passwd="easybot")

# Navigate to the URSim programs directory where PolyScope looks for files
try:
    ftp.cwd("/programs")
except:
    ftp.cwd("/root/.urprograms")

# Upload the file
with open(NEW_URCAP_FILE, "rb") as file:
    ftp.storbinary(f"STOR {NEW_URCAP_FILE}", file)

print("URCap file successfully uploaded to the robot storage.")
ftp.quit()
