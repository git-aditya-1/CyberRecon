import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from cyberrecon import create_app

@pytest.fixture
def app(tmp_path): return create_app({"TESTING":True,"DATABASE":str(tmp_path/"test.db"),"REPORT_DIR":str(tmp_path/"reports")})
@pytest.fixture
def client(app): return app.test_client()
