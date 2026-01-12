from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_access_token
from app.database import get_db, initialize_database
from app.dependencies import get_current_user
from app.schema import User
from app.users import UserModel, authenticate_user, get_password_hash

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code can go here
    initialize_database()
    yield
    # Shutdown code can go here


app = FastAPI(lifespan=lifespan)


@app.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    user = authenticate_user(db, form_data.username, form_data.password)
    print(user)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})

    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/user/me")
def read_user_me(current_user: User = Depends(get_current_user)):
    return current_user


@app.post("/user/createUser")
def create_user(
    user: User,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user),
):
    existing_user = db.execute(
        select(UserModel).where(UserModel.username == user.username)
    ).scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists"
        )

    hashed_password = get_password_hash(user.hashed_password)

    new_user = UserModel(
        username=user.username,
        hashed_password=hashed_password,
        email=user.email,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "message": "User created successfully",
        "user_id": new_user.id,
    }
