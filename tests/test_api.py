from fastapi.testclient import TestClient
from openhire.storage import SqlRepository
from openhire.main import create_app


def test_api(tmp_path,monkeypatch):
    token="test-only-token-0123456789abcdefghijk"
    monkeypatch.setenv("OPENHIRE_API_TOKEN",token)
    repo=SqlRepository("sqlite:///"+str(tmp_path/"api.db"));c=TestClient(create_app(repo));auth={"Authorization":"Bearer "+token}
    body={"name":"API Example","email":"api@example.test","job_id":"software-engineer","consent":True}
    assert c.get("/api/v1/jobs").status_code==200
    assert c.get("/openapi.json").status_code==200
    assert c.get("/api/v1/applications").status_code==401
    assert c.post("/api/v1/applications",headers=auth,json={**body,"consent":False}).status_code==422
    r=c.post("/api/v1/applications",headers=auth,json=body);assert r.status_code==201
    ident=r.json()["id"]
    assert c.patch(f"/api/v1/applications/{ident}/status",headers=auth,json={"status":"offer"}).status_code==200
    assert c.get("/api/v1/applications?status=offer",headers=auth).json()[0]["id"]==ident
    assert c.get("/api/v1/applications?limit=101",headers=auth).status_code==422
    assert c.patch("/api/v1/applications/missing/status",headers=auth,json={"status":"closed"}).status_code==404
    assert c.get("/api/v1/applications?offset=1",headers=auth).json()==[]


def test_api_disabled(tmp_path,monkeypatch):
    monkeypatch.delenv("OPENHIRE_API_TOKEN",raising=False)
    c=TestClient(create_app(SqlRepository("sqlite:///"+str(tmp_path/"disabled.db"))))
    assert c.get("/api/v1/applications").status_code==503
