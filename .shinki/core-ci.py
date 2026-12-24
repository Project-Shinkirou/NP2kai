from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corekit/tools/core-ci"))
from libretro_ci import main

if __name__ == "__main__":
    main()
