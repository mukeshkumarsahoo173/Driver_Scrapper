import sys
import subprocess
import os

# ---------------- INPUT ----------------
OEM_name = "lenovo"   # Change to "hp" or "lenovo"
url = "https://pcsupport.lenovo.com/tc/en/products/laptops-and-netbooks/thinkpad-x-series-laptops/thinkpad-x1-carbon-13th-gen-type-21ns-21nt/downloads/driver-list/"  # Put the target URL here
output_base = f"{OEM_name}_output"         # Base name for CSV, .csv will be added automatically

# ---------------- RUN SCRIPT ----------------
valid_scripts = {
    "dell": "dell.py",
    "hp": "hp.py",
    "lenovo": "lenovo.py"
}

oem_key = OEM_name.lower()
if oem_key not in valid_scripts:
    print(f"❌ Unknown OEM '{OEM_name}'. Valid options: {', '.join(valid_scripts)}")
    sys.exit(1)

script_path = os.path.join(os.path.dirname(__file__), valid_scripts[oem_key])
output_csv = f"{output_base}.csv"

print(f"▶️ Running {OEM_name} scraper for URL: {url}")
subprocess.run([sys.executable, script_path, url, output_csv], check=True)
