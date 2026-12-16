"""Optional trusted-operator background analytics; no public queue endpoint."""
from celery import Celery
from uuid import UUID
from app.core.database import SessionLocal
from app.repositories.user_repository import UserRepository

celery = Celery("datamind", broker="redis://redis:6379/0", backend="redis://redis:6379/1")
celery.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"], result_expires=600, worker_prefetch_multiplier=1)

@celery.task(name="datamind.analyze")
def analyze_dataset(dataset_id: str, user_id: str):
    from app.api.v1.endpoints.intelligence import analysis
    with SessionLocal() as db:
        user = UserRepository(db).get_by_id(UUID(user_id))
        if user is None or not user.is_active:
            raise ValueError("Inactive or missing user")
        return analysis(UUID(dataset_id), user, db)
