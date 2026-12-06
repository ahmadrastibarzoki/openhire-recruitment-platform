from openhire.storage import SqlRepository
from openhire.models import Application
from fastapi.testclient import TestClient
from openhire.main import create_app


def test_sqlite(tmp_path):
    url="sqlite:///"+str(tmp_path/"apps.db")
    repo=SqlRepository(url)
    client=TestClient(create_app(repo))
    assert client.post("/apply",data={"name":"Alex Example","email":"alex@example.test","job_id":"data-analyst","consent":"yes"}).status_code==201
    item=SqlRepository(url).list()[0]
    assert item.email=="alex@example.test"
    assert repo.set_status(item.id,"reviewing")
    assert repo.list()[0].status=="reviewing"
    assert not repo.set_status("missing","closed")
