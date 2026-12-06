import re
from fastapi.testclient import TestClient
from openhire.main import create_app
from openhire.storage import SqlRepository
from openhire.models import Application


def test_admin(tmp_path,monkeypatch):
    monkeypatch.setenv("OPENHIRE_ADMIN_PASSWORD","local-test-only-password")
    monkeypatch.setenv("OPENHIRE_SESSION_SECRET","local-test-only-secret-0123456789-abcdefgh")
    repo=SqlRepository("sqlite:///"+str(tmp_path/"admin.db"))
    item=Application(name="=1+1",email="alex@example.test",job_id="data-analyst",consent=True)
    repo.add(item);client=TestClient(create_app(repo))
    assert client.get("/admin/export.csv").status_code==401
    assert client.post("/admin/status",data={"application_id":item.id,"status":"offer","token":"bad"}).status_code==401
    page=client.get("/admin/login");token=re.search(r'name="token" value="([^"]+)"',page.text).group(1)
    assert client.post("/admin/login",data={"password_input":"bad","token":token}).status_code==401
    assert client.post("/admin/login",data={"password_input":"local-test-only-password","token":"bad"}).status_code==403
    r=client.post("/admin/login",data={"password_input":"local-test-only-password","token":token});assert r.status_code==200
    assert "Applicant pipeline" in r.text and "alex@example.test" in r.text
    token=re.search(r'name="token" value="([^"]+)"',r.text).group(1)
    assert client.post("/admin/status",data={"application_id":item.id,"status":"offer","token":"bad"}).status_code==403
    assert client.post("/admin/status",data={"application_id":item.id,"status":"offer","token":token}).status_code==200
    assert repo.list()[0].status=="offer"
    assert "alex@example.test" not in client.get("/admin?q=no-match").text
    assert "'=1+1" in client.get("/admin/export.csv").text
    assert client.post("/admin/logout",data={"token":token}).status_code==200
    assert client.get("/admin/export.csv").status_code==401
