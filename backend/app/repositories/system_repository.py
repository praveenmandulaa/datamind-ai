from sqlalchemy import text
from sqlalchemy.orm import Session


class SystemRepository:
    def __init__(self, db: Session):
        self.db = db

    def check_connection(self) -> bool:
        result = self.db.execute(text("SELECT 1"))
        return result.scalar_one() == 1
