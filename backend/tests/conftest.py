import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.config import settings
from app.core.database import Base, get_db
from app.modules.equipment.models.equipment import Equipment


# Construct a test database URL from the existing configuration.
TEST_DATABASE_URL = settings.DATABASE_URL

from sqlalchemy.engine import make_url

TEST_DATABASE_URL = make_url(TEST_DATABASE_URL).set(
    database="equips_test"
)


@pytest.fixture(scope="session")
def test_engine():
    # Safety guard: refuse to run against any other database.
    assert TEST_DATABASE_URL.database == "equips_test", (
        "Tests must only run against equips_test!"
    )

    engine = create_engine(
        TEST_DATABASE_URL,
        pool_pre_ping=True,
    )

    # Create the tables required by our test suite.
    Base.metadata.create_all(bind=engine)

    yield engine

    # Remove test tables when the test session ends.
    Base.metadata.drop_all(bind=engine)

    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    db = TestingSessionLocal()

    # Ensure each test starts with an empty equipment table.
    db.execute(delete(Equipment))
    db.commit()

    yield db

    # Clean up records created during the test.
    db.execute(delete(Equipment))
    db.commit()

    db.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
