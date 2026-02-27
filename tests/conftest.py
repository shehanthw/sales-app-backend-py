import os
import tempfile
import importlib
import pytest

from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def client():
    # use a temporary sqlite file for tests
    tmp = tempfile.NamedTemporaryFile(prefix="test_db_", suffix=".db", delete=False)
    tmp.close()
    os.environ["CUSTOMER_DB"] = tmp.name

    # reload DB and main so they pick up the env var
    import db
    importlib.reload(db)
    import main
    importlib.reload(main)

    client = TestClient(main.app)
    yield client
    client.close()
    try:
        os.unlink(tmp.name)
    except OSError:
        pass
