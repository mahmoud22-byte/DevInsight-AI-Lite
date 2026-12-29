from pathlib import Path
from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from . import crud, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="DevInsight AI Lite", version="0.4.0")

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


# =========================================================
# Web UI Routes (Jinja2 + Bootstrap Full-Stack Workflow)
# =========================================================
@app.get("/", response_class=HTMLResponse, tags=["Web UI"])
def home_page(
    request: Request,
    q: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    sort_priority: str | None = Query(default=None),
    msg: str | None = Query(default=None),
    err: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    issues = crud.list_issues(
        db,
        q=q or None,
        priority=priority or None,
        status=status_filter or None,
        sort_priority=sort_priority or None,
    )
    summary = crud.get_summary_counts(db)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "issues": issues,
            "summary": summary,
            "q": q or "",
            "priority": priority or "",
            "status_filter": status_filter or "",
            "sort_priority": sort_priority or "",
            "msg": msg,
            "err": err,
        },
    )


@app.get("/issues/new", response_class=HTMLResponse, tags=["Web UI"])
def new_issue_page(request: Request, db: Session = Depends(get_db)):
    users = crud.list_users(db)
    developers = crud.list_users(db, role="developer")
    return templates.TemplateResponse(
        request,
        "issue_form.html",
        {
            "mode": "create",
            "issue": None,
            "users": users,
            "developers": developers,
            "error": None,
            "form_data": {},
        },
    )


@app.post("/issues/new", response_class=HTMLResponse, tags=["Web UI"])
def submit_new_issue(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    priority: str = Form("Medium"),
    reporter_id: int = Form(...),
    assignee_id: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    parsed_assignee = int(assignee_id) if assignee_id and assignee_id.strip().isdigit() else None
    try:
        payload = schemas.IssueCreate(
            title=title,
            description=description,
            priority=priority,
            reporter_id=reporter_id,
            assignee_id=parsed_assignee,
        )
    except Exception as exc:
        users = crud.list_users(db)
        developers = crud.list_users(db, role="developer")
        return templates.TemplateResponse(
            request,
            "issue_form.html",
            {
                "mode": "create",
                "issue": None,
                "users": users,
                "developers": developers,
                "error": f"Validation error: {exc}",
                "form_data": {
                    "title": title,
                    "description": description,
                    "priority": priority,
                    "reporter_id": reporter_id,
                    "assignee_id": assignee_id,
                },
            },
            status_code=400,
        )

    issue, err = crud.create_issue(db, payload)
    if err:
        users = crud.list_users(db)
        developers = crud.list_users(db, role="developer")
        return templates.TemplateResponse(
            request,
            "issue_form.html",
            {
                "mode": "create",
                "issue": None,
                "users": users,
                "developers": developers,
                "error": f"Could not create issue: {err.replace('_', ' ')}",
                "form_data": {
                    "title": title,
                    "description": description,
                    "priority": priority,
                    "reporter_id": reporter_id,
                    "assignee_id": assignee_id,
                },
            },
            status_code=400,
        )
    return RedirectResponse(url=f"/issues/{issue.issue_id}/view?msg=Issue+created+successfully", status_code=303)


@app.get("/issues/{issue_id}/view", response_class=HTMLResponse, tags=["Web UI"])
def view_issue_page(
    request: Request,
    issue_id: int,
    msg: str | None = Query(default=None),
    err: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    issue = crud.get_issue(db, issue_id)
    if not issue:
        return templates.TemplateResponse(
            request,
            "not_found.html",
            {"issue_id": issue_id},
            status_code=404,
        )
    history = crud.get_issue_history(db, issue_id)
    developers = crud.list_users(db, role="developer")
    return templates.TemplateResponse(
        request,
        "issue_detail.html",
        {
            "issue": issue,
            "history": history,
            "developers": developers,
            "msg": msg,
            "err": err,
        },
    )


@app.get("/issues/{issue_id}/edit", response_class=HTMLResponse, tags=["Web UI"])
def edit_issue_page(request: Request, issue_id: int, db: Session = Depends(get_db)):
    issue = crud.get_issue(db, issue_id)
    if not issue:
        return templates.TemplateResponse(
            request,
            "not_found.html",
            {"issue_id": issue_id},
            status_code=404,
        )
    users = crud.list_users(db)
    developers = crud.list_users(db, role="developer")
    return templates.TemplateResponse(
        request,
        "issue_form.html",
        {
            "mode": "edit",
            "issue": issue,
            "users": users,
            "developers": developers,
            "error": None,
            "form_data": {},
        },
    )


@app.post("/issues/{issue_id}/edit", response_class=HTMLResponse, tags=["Web UI"])
def submit_edit_issue(
    request: Request,
    issue_id: int,
    title: str = Form(...),
    description: str = Form(...),
    priority: str = Form(...),
    status_val: str = Form(..., alias="status"),
    assignee_id: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    issue = crud.get_issue(db, issue_id)
    if not issue:
        return templates.TemplateResponse(request, "not_found.html", {"issue_id": issue_id}, status_code=404)

    parsed_assignee = int(assignee_id) if assignee_id and assignee_id.strip().isdigit() else None
    try:
        payload = schemas.IssueUpdate(
            title=title,
            description=description,
            priority=priority,
            status=status_val,
            assignee_id=parsed_assignee,
        )
    except Exception as exc:
        users = crud.list_users(db)
        developers = crud.list_users(db, role="developer")
        return templates.TemplateResponse(
            request,
            "issue_form.html",
            {
                "mode": "edit",
                "issue": issue,
                "users": users,
                "developers": developers,
                "error": f"Validation error: {exc}",
                "form_data": {},
            },
            status_code=400,
        )

    updated, err = crud.update_issue(db, issue_id, payload)
    if err:
        users = crud.list_users(db)
        developers = crud.list_users(db, role="developer")
        return templates.TemplateResponse(
            request,
            "issue_form.html",
            {
                "mode": "edit",
                "issue": issue,
                "users": users,
                "developers": developers,
                "error": f"Could not update issue: {err.replace('_', ' ')}",
                "form_data": {},
            },
            status_code=400,
        )
    return RedirectResponse(url=f"/issues/{updated.issue_id}/view?msg=Issue+updated+successfully", status_code=303)


# =========================================================
# REST API Routes (Week 3 Backend + Fetch API support)
# =========================================================
@app.get("/api/health", tags=["API"])
def health_check():
    return {"status": "ok", "service": "DevInsight AI Lite API"}


@app.post("/users", response_model=schemas.UserRead, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_user(db, payload)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Email already exists")


@app.get("/users", response_model=list[schemas.UserRead], tags=["Users"])
def list_users(db: Session = Depends(get_db)):
    return crud.list_users(db)


@app.post("/issues", response_model=schemas.IssueRead, status_code=status.HTTP_201_CREATED, tags=["Issues"])
def create_issue(payload: schemas.IssueCreate, db: Session = Depends(get_db)):
    issue, err = crud.create_issue(db, payload)
    if err == "reporter_not_found":
        raise HTTPException(status_code=400, detail="Reporter user does not exist")
    if err == "assignee_not_found":
        raise HTTPException(status_code=400, detail="Assignee user does not exist")
    if err == "assignee_not_developer":
        raise HTTPException(status_code=400, detail="Assignee must have developer role")
    return issue


@app.get("/issues", response_model=list[schemas.IssueRead], tags=["Issues"])
def list_issues(
    q: str | None = Query(default=None, description="Search by issue ID or title"),
    priority: schemas.PriorityType | None = Query(default=None),
    status_filter: schemas.StatusType | None = Query(default=None, alias="status"),
    sort_priority: str | None = Query(default=None, pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    return crud.list_issues(db, q=q, priority=priority, status=status_filter, sort_priority=sort_priority)


@app.get("/issues/{issue_id}", response_model=schemas.IssueRead, tags=["Issues"])
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = crud.get_issue(db, issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


@app.get("/issues/{issue_id}/history", response_model=list[schemas.IssueHistoryRead], tags=["Issues"])
def get_issue_history(issue_id: int, db: Session = Depends(get_db)):
    issue = crud.get_issue(db, issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    return crud.get_issue_history(db, issue_id)


@app.patch("/issues/{issue_id}", response_model=schemas.IssueRead, tags=["Issues"])
def update_issue(issue_id: int, payload: schemas.IssueUpdate, db: Session = Depends(get_db)):
    issue, err = crud.update_issue(db, issue_id, payload)
    if err == "issue_not_found":
        raise HTTPException(status_code=404, detail="Issue not found")
    if err == "assignee_not_found":
        raise HTTPException(status_code=400, detail="Assignee user does not exist")
    if err == "assignee_not_developer":
        raise HTTPException(status_code=400, detail="Assignee must have developer role")
    return issue


@app.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Issues"])
def delete_issue(issue_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_issue(db, issue_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Issue not found")
