import os, secrets
from typing import Literal
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from .models import Application, ApplicationInput, JOBS

class StatusUpdate(BaseModel):
    status: Literal["new","reviewing","interview","offer","closed"]


def api_router(repository):
    router=APIRouter(prefix="/api/v1")
    token=os.environ.get("OPENHIRE_API_TOKEN","")
    scheme=HTTPBearer(auto_error=False)
    def authenticate(auth:HTTPAuthorizationCredentials|None=Depends(scheme)):
        if len(token)<32:
            raise HTTPException(503,"API access not configured")
        if not auth or not secrets.compare_digest(auth.credentials.encode(),token.encode()):
            raise HTTPException(401,"Invalid credentials",headers={"WWW-Authenticate":"Bearer"})
    protected=[Depends(authenticate)]

    @router.get("/jobs")
    def jobs():
        return [{"id":k,"title":v} for k,v in JOBS.items()]

    @router.post("/applications",response_model=Application,status_code=201,dependencies=protected)
    def create(form:ApplicationInput):
        item=Application(**form.model_dump());repository.add(item);return item

    @router.get("/applications",response_model=list[Application],dependencies=protected)
    def list_applications(status:Literal["new","reviewing","interview","offer","closed"]|None=None,limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
        return [a for a in repository.list() if status is None or a.status==status][offset:offset+limit]

    @router.patch("/applications/{application_id}/status",dependencies=protected)
    def update_status(application_id:str,body:StatusUpdate):
        if not repository.set_status(application_id,body.status):
            raise HTTPException(404,"Application not found")
        return {"id":application_id,"status":body.status}
    return router
