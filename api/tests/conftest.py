import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def client():
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("DATABASE_URL is not set; API tests need the warehouse")
    from fastapi.testclient import TestClient
    from api.main import app

    with TestClient(app) as c:
        yield c
