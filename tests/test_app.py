from fastapi.testclient import TestClient
from openhire.main import create_app
from openhire.storage import ExcelRepository
from openhire.models import Application
from openpyxl import load_workbook
import pytest

@pytest.fixture
def repo(tmp_path):
    return ExcelRepository(tmp_path / "applications.xlsx")

@pytest.fixture
def client(repo):
    return TestClient(create_app(repo))

DATA = {"name":"Alex Example", "email":"alex@example.test", "job_id":"data-analyst", "note":"Synthetic only", "consent":"yes"}

def test_home(client):
    assert client.get("/").status_code == 200
    assert "Data Analyst" in client.get("/").text
    assert client.get("/health").json() == {"status":"ok"}

def test_apply(client,repo):
    assert client.post("/apply",data=DATA).status_code == 201
    item=repo.list()[0]
    assert item.email=="alex@example.test" and item.status=="new"

@pytest.mark.parametrize("field,value",[("email","invalid"),("job_id","missing"),("consent","no"),("name"," ")])
def test_invalid(client,repo,field,value):
    assert client.post("/apply",data={**DATA,field:value}).status_code==422
    assert repo.list()==[]

def test_excel_formula_is_text(repo):
    item=Application(name="=1+1",email="alex@example.test",job_id="data-analyst",consent=True)
    repo.add(item)
    book=load_workbook(repo.path)
    assert book.active["A2"].data_type=="s"
    assert repo.list()[0].name=="=1+1"
    book.close()
