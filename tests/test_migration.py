from openhire.storage import ExcelRepository, SqlRepository
from openhire.models import Application
from openhire.migrate import migrate
import os
import pytest


def test_excel_import_idempotent(tmp_path):
    src=ExcelRepository(tmp_path/"old.xlsx")
    dst=SqlRepository("sqlite:///"+str(tmp_path/"new.db"))
    item=Application(name="Alex Example",email="alex@example.test",job_id="data-analyst",consent=True)
    src.add(item)
    assert migrate(src,dst)=={"inserted":1,"skipped":0}
    assert migrate(src,dst)=={"inserted":0,"skipped":1}
    assert dst.list()[0].model_dump()==item.model_dump()

@pytest.mark.skipif(not os.getenv("OPENHIRE_TEST_POSTGRES_URL"),reason="Dedicated PostgreSQL test database not configured")
def test_postgres():
    repo=SqlRepository(os.environ["OPENHIRE_TEST_POSTGRES_URL"])
    item=Application(name="Postgres Example",email="pg@example.test",job_id="data-analyst",consent=True)
    repo.add(item)
    assert repo.set_status(item.id,"interview")
    assert next(a for a in repo.list() if a.id==item.id).status=="interview"
