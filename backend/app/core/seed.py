from sqlalchemy.dialects.postgresql import insert

from app.core.database import SessionLocal
from app.models import Role

DEFAULT_ROLES = [
    {
        "name": "USER",
        "description": "Standard platform user",
    },
    {
        "name": "ADMIN",
        "description": "Platform administrator",
    },
    {
        "name": "SUPERADMIN",
        "description": "Platform super administrator",
    },
]


def seed_roles() -> None:
    with SessionLocal.begin() as db:
        for role in DEFAULT_ROLES:
            statement = insert(Role).values(**role)

            statement = statement.on_conflict_do_update(
                index_elements=[Role.name],
                set_={
                    "description": role["description"],
                },
            )

            db.execute(statement)

            print(f"Seeded role: {role['name']}")

    print("Database seeding completed successfully.")


if __name__ == "__main__":
    seed_roles()
