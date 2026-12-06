import secrets, os, csv, io
from fastapi import Request, Form, HTTPException
from fastapi.responses import RedirectResponse, StreamingResponse
from starlette.middleware.sessions import SessionMiddleware
from .models import STATUSES, JOBS


def safe_equal(a,b):
    return secrets.compare_digest(a.encode("utf-8"),b.encode("utf-8"))


def configure_admin(app, repository, templates):
    password=os.getenv("OPENHIRE_ADMIN_PASSWORD","")
    secret=os.getenv("OPENHIRE_SESSION_SECRET","")
    enabled=len(password)>=12 and len(secret)>=32
    app.add_middleware(SessionMiddleware,secret_key=secret if enabled else secrets.token_urlsafe(32),https_only=os.getenv("OPENHIRE_SECURE_COOKIE")=="1",same_site="strict",max_age=3600)

    def csrf(request):
        if "csrf" not in request.session:
            request.session["csrf"]=secrets.token_urlsafe(32)
        return request.session["csrf"]

    def guard(request):
        if not enabled:
            raise HTTPException(503,"Administration not configured")
        if request.session.get("admin") is not True:
            raise HTTPException(401,"Authentication required")

    def check_csrf(request,value):
        expected=request.session.get("csrf","")
        if not expected or not safe_equal(expected,value):
            raise HTTPException(403,"Invalid CSRF token")

    @app.get("/admin/login")
    def login_page(request:Request):
        if not enabled:
            raise HTTPException(503,"Administration not configured")
        return templates.TemplateResponse(request,"login.html",{"csrf":csrf(request)},headers={"Cache-Control":"no-store"})

    @app.post("/admin/login")
    def login(request:Request,password_input:str=Form(...),token:str=Form(...)):
        if not enabled:
            raise HTTPException(503,"Administration not configured")
        check_csrf(request,token)
        if not safe_equal(password_input,password):
            return templates.TemplateResponse(request,"login.html",{"csrf":csrf(request),"error":"Invalid credentials"},status_code=401,headers={"Cache-Control":"no-store"})
        request.session.clear()
        request.session.update({"admin":True,"csrf":secrets.token_urlsafe(32)})
        return RedirectResponse("/admin",status_code=303)

    @app.get("/admin")
    def dashboard(request:Request,q:str="",status:str=""):
        if not enabled:
            raise HTTPException(503,"Administration not configured")
        if request.session.get("admin") is not True:
            return RedirectResponse("/admin/login",status_code=303)
        all_items=repository.list()
        selected=[a for a in all_items if (not q or q.casefold() in (a.name+" "+a.email).casefold()) and (not status or a.status==status)]
        counts={s:sum(a.status==s for a in all_items) for s in STATUSES}
        return templates.TemplateResponse(request,"admin.html",{"items":selected,"jobs":JOBS,"statuses":STATUSES,"counts":counts,"csrf":csrf(request),"q":q,"status":status},headers={"Cache-Control":"no-store"})

    @app.post("/admin/status")
    def status_update(request:Request,application_id:str=Form(...),status:str=Form(...),token:str=Form(...)):
        guard(request);check_csrf(request,token)
        if status not in STATUSES:
            raise HTTPException(422,"Invalid status")
        if not repository.set_status(application_id,status):
            raise HTTPException(404,"Application not found")
        return RedirectResponse("/admin",status_code=303)

    @app.post("/admin/logout")
    def logout(request:Request,token:str=Form(...)):
        guard(request);check_csrf(request,token);request.session.clear()
        return RedirectResponse("/admin/login",status_code=303)

    @app.get("/admin/export.csv")
    def export(request:Request):
        guard(request)
        buffer=io.StringIO();writer=csv.writer(buffer)
        fields=("id","name","email","job_id","status","created_at")
        writer.writerow(fields)
        def safe_cell(v):
            return "'"+v if v.lstrip().startswith(("=","+","-","@")) or v.startswith(("\t","\r","\n")) else v
        for item in repository.list():
            writer.writerow([safe_cell(str(getattr(item,k))) for k in fields])
        return StreamingResponse(iter([buffer.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=applications.csv","Cache-Control":"no-store"})
