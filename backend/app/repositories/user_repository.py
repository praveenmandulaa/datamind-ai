from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Role, User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> User | None:
        statement = (
            select(User)
            .options(selectinload(User.roles))
            .where(User.email == email.strip().lower())
        )

        return self.db.scalar(statement)

    def get_by_id(self, user_id: UUID) -> User | None:
        statement = (
            select(User).options(selectinload(User.roles)).where(User.id == user_id)
        )

        return self.db.scalar(statement)

    def get_role(self, name: str) -> Role | None:
        return self.db.scalar(select(Role).where(Role.name == name))

    def create(
        self,
        email: str,
        full_name: str,
        password_hash: str,
        role_name: str = "USER",
    ) -> User:
        role = self.get_role(role_name)

        if role is None:
            raise RuntimeError("Required role is not seeded.")

        user = User(
            email=email.strip().lower(),
            full_name=full_name.strip(),
            password_hash=password_hash,
            is_active=True,
            roles=[role],
        )

        self.db.add(user)
        self.db.flush()

        return user
