import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = ROOT / "LogistPro2024.py"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

spec = importlib.util.spec_from_file_location("logistpro_original", MODULE_PATH)
_module = importlib.util.module_from_spec(spec)
sys.modules["logistpro_original"] = _module
spec.loader.exec_module(_module)


@pytest.fixture(scope="session")
def legacy():
    return _module