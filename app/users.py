from unittest.mock import Base

from passlib.context import CryptContext
from sqlalchemy import Integer, String, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.schema import UserInDB

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserModel(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String, unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def authenticate_user(db: Session, username: str, password: str) -> UserInDB | None:
    user = get_by_username(db, username)

    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def get_by_username(db: Session, username: str) -> UserInDB | None:
    user = db.execute(
        select(UserModel).where(UserModel.username == username)
    ).scalar_one_or_none()

    return UserInDB.model_validate(user) if user else None
