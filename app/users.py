import bcrypt
from sqlalchemy import Integer, String, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.database import Base
from app.schema import UserInDB


class UserModel(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
    )
    hashed_password: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
    )


def get_password_hash(password: str) -> str:
    # bcrypt requires bytes and has a max length of 72 bytes
    pwd_bytes = password.encode("utf-8")
    return bcrypt.hashpw(pwd_bytes, bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    pwd_bytes = plain_password.encode("utf-8")
    return bcrypt.checkpw(pwd_bytes, hashed_password.encode("utf-8"))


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
