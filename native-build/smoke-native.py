import subprocess
import sys
from pathlib import Path

for test in sorted(Path(__file__).parent.glob("smoke-*.py")):
    if test.name != "smoke-native.py":
        if test.name == "smoke-installed.py":
            continue
        subprocess.run([sys.executable, "-X", "faulthandler", "-u", str(test)], check=True)
print("All native smoke tests passed")
