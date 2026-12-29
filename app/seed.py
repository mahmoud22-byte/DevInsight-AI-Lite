from .crud import create_issue, create_user, list_users
from .database import Base, SessionLocal, engine
from .schemas import IssueCreate, UserCreate


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if list_users(db):
            print("Database already seeded.")
            return

        reporter = create_user(
            db,
            UserCreate(
                name="Sample Reporter",
                email="reporter@example.com",
                password="password123",
                role="reporter",
            ),
        )
        developer = create_user(
            db,
            UserCreate(
                name="Sample Developer",
                email="dev@example.com",
                password="password123",
                role="developer",
            ),
        )
        create_issue(
            db,
            IssueCreate(
                title="Login button misaligned on mobile",
                description="On narrow viewports, the login button overlaps the footer link.",
                priority="High",
                reporter_id=reporter.user_id,
                assignee_id=developer.user_id,
            ),
        )
        create_issue(
            db,
            IssueCreate(
                title="Add pagination to issue list",
                description="When there are more than 20 issues, add next/previous pagination controls.",
                priority="Medium",
                reporter_id=reporter.user_id,
                assignee_id=developer.user_id,
            ),
        )
        print("Seed completed successfully.")
    except Exception as e:
        print(f"Seed failed: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
