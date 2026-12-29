from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from . import crud, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DevInsight AI Lite API", version="0.3.0")


@app.get("/", tags=["Health"])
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
