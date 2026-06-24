"""
Install a .urcap file into URSim and keep it active across container restarts.

PolyScope only activates URCaps installed through its own user-install path
(/ursim/.urcaps/).  JARs placed in the system auto-deploy dir (bundle/) are
visible to Felix/OSGi but PolyScope refuses to start them at the application
layer, showing "newer version" in Inactive URCaps.

Strategy:
  1. Mount a host directory at /ursim/.urcaps/ so the JAR persists across
     container recreations.
  2. Place the JAR there with its OSGi-canonical name
     (<Bundle-SymbolicName>-<Bundle-Version>.jar).
  3. Patch default.installation (gzipped XML) to add the URCap Contributed
     entry so PolyScope installs it from /ursim/.urcaps/ on every startup.
  4. Start the container with NO /urcaps mount — we do not want the entrypoint
     to copy the JAR into bundle/ (the system dir), which PolyScope ignores for
     user URCaps and which caused all the earlier conflicts.

Usage:
    python3 urcap.py [path/to/file.urcap]   # install / update URCap
    python3 urcap.py --start                 # start URSim with correct volumes

If no argument is given, uses URCAP_FILE defined below.
"""

import gzip
import os
import re
import shutil
import subprocess
import sys
import zipfile

URCAP_FILE = "imagereceiver-1.0-SNAPSHOT.urcap"
URSIM_IMAGE = "universalrobots/ursim"

HOST_PROGRAMS_DIR  = os.path.expanduser("~/Desktop/ursim_programs")
# PolyScope's user URCap store — maps to /ursim/.urcaps/ inside the container.
HOST_URCAP_STORE   = os.path.expanduser("~/Desktop/ursim_urcap_store")
INSTALLATION_FILE  = os.path.join(HOST_PROGRAMS_DIR, "default.installation")


def read_manifest(urcap_path):
    """Return a dict of MANIFEST.MF headers from a .urcap/.jar file."""
    with zipfile.ZipFile(urcap_path) as z:
        with z.open("META-INF/MANIFEST.MF") as f:
            raw = f.read().decode("utf-8")
    unfolded = raw.replace("\r\n ", "").replace("\n ", "")
    headers = {}
    for line in unfolded.splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            headers[k.strip()] = v.strip()
    return headers


def osgi_jar_name(headers):
    bsn = headers.get("Bundle-SymbolicName", "").split(";")[0].strip()
    bv  = headers.get("Bundle-Version", "1.0.0")
    return f"{bsn}-{bv}.jar"


def patch_installation(headers, installation_file):
    """Add (or refresh) the URCap Contributed entry in default.installation."""
    if not os.path.exists(installation_file):
        print(f"  {installation_file} not found — skipping patch")
        return

    bsn    = headers.get("Bundle-SymbolicName", "").split(";")[0].strip()
    name   = headers.get("Bundle-Name", bsn)
    vendor = headers.get("Bundle-Vendor", "")

    # PolyScope stores the installation node's getType() return as the id.
    # For imagereceiver that is "Image Receiver"; for other URCaps it may differ.
    # We use Bundle-Name as a reasonable default since they typically match.
    node_type = name

    entry = (
        f'<Contributed ownerId="{bsn}" id="{node_type}" '
        f'installationContributionTitle="{name}" '
        f'vendor="{vendor}" name="{name}"/>'
    )

    with gzip.open(installation_file, "rb") as f:
        xml = f.read().decode("utf-8")

    # Remove any existing entry for this BSN so we don't duplicate.
    xml = re.sub(
        rf'<Contributed[^>]*ownerId="{re.escape(bsn)}"[^/]*/>\s*',
        "",
        xml,
    )

    if "<URCaps>" in xml:
        xml = xml.replace("<URCaps>", f"<URCaps>\n      {entry}", 1)
    else:
        # No URCaps section at all — insert one before </Installation>
        xml = xml.replace("</Installation>",
                          f"  <URCaps>\n      {entry}\n    </URCaps>\n</Installation>")

    with gzip.open(installation_file, "wb") as f:
        f.write(xml.encode("utf-8"))

    print(f"  Patched {installation_file} with Contributed entry for {bsn}")


def find_ursim_container():
    result = subprocess.run(
        ["docker", "ps", "--format", "{{.ID}}\t{{.Image}}\t{{.Names}}"],
        capture_output=True, text=True,
    )
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and URSIM_IMAGE in parts[1]:
            return parts[0], parts[2] if len(parts) > 2 else parts[0]
    return None, None


def install_urcap(urcap_path):
    os.makedirs(HOST_URCAP_STORE, exist_ok=True)
    os.makedirs(HOST_PROGRAMS_DIR, exist_ok=True)

    headers  = read_manifest(urcap_path)
    jar_name = osgi_jar_name(headers)

    # Clear previous JARs from the store (one version at a time).
    for f in os.listdir(HOST_URCAP_STORE):
        if f.endswith(".jar") or f.endswith(".urcap"):
            os.remove(os.path.join(HOST_URCAP_STORE, f))

    dest = os.path.join(HOST_URCAP_STORE, jar_name)
    shutil.copy2(urcap_path, dest)
    print(f"Copied {urcap_path} -> {dest}")

    # Also drop the .urcap in programs/ so the user can reinstall via the
    # PolyScope + button if needed (best-effort, may fail if dir is root-owned).
    try:
        shutil.copy2(urcap_path, os.path.join(HOST_PROGRAMS_DIR,
                                               os.path.basename(urcap_path)))
    except PermissionError:
        pass

    container_id, name = find_ursim_container()
    if container_id:
        print(f"Stopping container {name} ({container_id[:12]})...")
        subprocess.run(["docker", "stop", container_id], check=True)
        subprocess.run(["docker", "rm",   container_id], check=True)
    start_ursim()
    print("Done. PolyScope will install the URCap from /ursim/.urcaps/ on startup.")


def start_ursim():
    os.makedirs(HOST_PROGRAMS_DIR, exist_ok=True)
    os.makedirs(HOST_URCAP_STORE,  exist_ok=True)

    subprocess.run(["docker", "rm", "-f", "ursim"], capture_output=True)

    print("Starting URSim...")
    subprocess.run([
        "docker", "run", "-d",
        "--name", "ursim",
        "--restart", "unless-stopped",
        "-p", "5900:5900",
        "-p", "6080:6080",
        "-p", "29999:29999",
        "-p", "30001:30001",
        "-p", "30002:30002",
        "-p", "30003:30003",
        "-p", "30004:30004",
        "-e", "ROBOT_MODEL=UR10",
        "-v", f"{HOST_PROGRAMS_DIR}:/ursim/programs",
        # Mount PolyScope's user URCap store so installed URCaps survive
        # container recreations.  PolyScope reads /ursim/.urcaps/ on startup
        # and installs any JARs referenced in default.installation.
        "-v", f"{HOST_URCAP_STORE}:/ursim/.urcaps",
        "universalrobots/ursim_e-series",
    ], check=True)
    print("URSim started.")
    print(f"  Programs dir  : {HOST_PROGRAMS_DIR}")
    print(f"  URCap store   : {HOST_URCAP_STORE}  →  /ursim/.urcaps/")
    print("Connect via VNC on port 5900 or browser at http://localhost:6080")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--start":
        start_ursim()
    else:
        urcap_path = sys.argv[1] if len(sys.argv) > 1 else URCAP_FILE
        install_urcap(urcap_path)
