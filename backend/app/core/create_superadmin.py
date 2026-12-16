from getpass import getpass

from pydantic import EmailStr, TypeAdapter

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository


def main() -> None:
    email = input("Superadmin email: ").strip().lower()

    email = str(TypeAdapter(EmailStr).validate_python(email))

    full_name = input("Full name: ").strip()

    if len(full_name) < 2 or len(full_name) > 150:
        raise SystemExit("Invalid full name.")

    password = getpass("Password (minimum 12 characters): ")
    confirm = getpass("Confirm password: ")

    if password != confirm:
        raise SystemExit("Passwords do not match.")

    if not 12 <= len(password) <= 128:
        raise SystemExit("Invalid password length.")

    with SessionLocal.begin() as db:
        repository = UserRepository(db)

        if repository.get_by_email(email):
            raise SystemExit("User already exists. No changes made.")

        repository.create(
            email=email,
            full_name=full_name,
            password_hash=hash_password(password),
            role_name="SUPERADMIN",
        )

    print("Superadmin created successfully.")


if __name__ == "__main__":
    main()
