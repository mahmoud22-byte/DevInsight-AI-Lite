import hashlib
from sqlalchemy import case, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from .models import Issue, IssueHistory, User
from .schemas import IssueCreate, IssueUpdate, UserCreate


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def create_user(db: Session, payload: UserCreate) -> User:
    user = User(
        name=payload.name.strip(),
        email=payload.email.lower(),
        password_hash=_hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
        return user
    except SQLAlchemyError:
        db.rollback()
        raise


def list_users(db: Session, role: str | None = None) -> list[User]:
    stmt = select(User)
    if role:
        stmt = stmt.where(User.role == role)
    stmt = stmt.order_by(User.user_id.asc())
    return list(db.scalars(stmt).all())


def _validate_reporter_and_assignee(db: Session, reporter_id: int, assignee_id: int | None):
    reporter = db.get(User, reporter_id)
    if not reporter:
        return "reporter_not_found"

    if assignee_id is not None:
        assignee = db.get(User, assignee_id)
        if not assignee:
            return "assignee_not_found"
        if assignee.role != "developer":
            return "assignee_not_developer"
    return None


def create_issue(db: Session, payload: IssueCreate):
    err = _validate_reporter_and_assignee(db, payload.reporter_id, payload.assignee_id)
    if err:
        return None, err

    issue = Issue(
        title=payload.title.strip(),
        description=payload.description.strip(),
        priority=payload.priority,
        status="Open",
        reporter_id=payload.reporter_id,
        assignee_id=payload.assignee_id,
    )
    db.add(issue)
    try:
        db.commit()
        db.refresh(issue)
        return issue, None
    except SQLAlchemyError:
        db.rollback()
        raise


def list_issues(
    db: Session,
    q: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    sort_priority: str | None = None,
):
    stmt = select(Issue)

    if q:
        q_clean = q.strip()
        if q_clean.isdigit():
            stmt = stmt.where((Issue.issue_id == int(q_clean)) | (Issue.title.ilike(f"%{q_clean}%")))
        else:
            stmt = stmt.where(Issue.title.ilike(f"%{q_clean}%"))

    if priority:
        stmt = stmt.where(Issue.priority == priority)
    if status:
        stmt = stmt.where(Issue.status == status)

    priority_rank = case(
        (Issue.priority == "High", 3),
        (Issue.priority == "Medium", 2),
        (Issue.priority == "Low", 1),
        else_=0,
    )
    if sort_priority == "desc":
        stmt = stmt.order_by(priority_rank.desc(), Issue.issue_id.desc())
    elif sort_priority == "asc":
        stmt = stmt.order_by(priority_rank.asc(), Issue.issue_id.asc())
    else:
        stmt = stmt.order_by(Issue.issue_id.desc())

    return list(db.scalars(stmt).all())


def get_issue(db: Session, issue_id: int) -> Issue | None:
    return db.get(Issue, issue_id)


def get_issue_history(db: Session, issue_id: int) -> list[IssueHistory]:
    stmt = select(IssueHistory).where(IssueHistory.issue_id == issue_id).order_by(IssueHistory.changed_at.desc())
    return list(db.scalars(stmt).all())


def update_issue(db: Session, issue_id: int, payload: IssueUpdate):
    issue = db.get(Issue, issue_id)
    if not issue:
        return None, "issue_not_found"

    if payload.assignee_id is not None:
        assignee = db.get(User, payload.assignee_id)
        if not assignee:
            return None, "assignee_not_found"
        if assignee.role != "developer":
            return None, "assignee_not_developer"
        issue.assignee_id = payload.assignee_id

    if payload.title is not None:
        issue.title = payload.title.strip()
    if payload.description is not None:
        issue.description = payload.description.strip()
    if payload.priority is not None:
        issue.priority = payload.priority

    if payload.status is not None and payload.status != issue.status:
        actor_id = payload.changed_by or issue.assignee_id or issue.reporter_id
        history = IssueHistory(
            issue_id=issue.issue_id,
            changed_by=actor_id,
            old_status=issue.status,
            new_status=payload.status,
        )
        db.add(history)
        issue.status = payload.status

    try:
        db.commit()
        db.refresh(issue)
        return issue, None
    except SQLAlchemyError:
        db.rollback()
        raise


def delete_issue(db: Session, issue_id: int) -> bool:
    issue = db.get(Issue, issue_id)
    if not issue:
        return False
    db.delete(issue)
    try:
        db.commit()
        return True
    except SQLAlchemyError:
        db.rollback()
        raise


def get_summary_counts(db: Session) -> dict[str, int]:
    issues = list_issues(db)
    summary = {"total": len(issues), "Open": 0, "In Progress": 0, "Resolved": 0, "Closed": 0}
    for item in issues:
        if item.status in summary:
            summary[item.status] += 1
    return summary
