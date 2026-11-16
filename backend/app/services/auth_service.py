from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.logging_config import get_logger
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserLogin, Token
from app.utils.security import verify_password, get_password_hash, create_access_token

logger = get_logger(__name__)


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def register(self, user_data: UserCreate) -> Token:
        if user_data.password != user_data.password_confirm:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Passwords do not match")
        if self.user_repo.get_by_email(user_data.email):
            logger.warning("Registration with existing email: %s", user_data.email)
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
        if self.user_repo.get_by_username(user_data.username):
            logger.warning("Registration with existing username: %s", user_data.username)
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
        password_hash = get_password_hash(user_data.password)
        user = self.user_repo.create(user_data, password_hash)
        access_token = create_access_token(data={"sub": user.id})
        logger.info("User registered: id=%s email=%s", user.id, user.email)
        return Token(access_token=access_token)

    def login(self, login_data: UserLogin) -> Token:
        user = self.user_repo.get_by_email(login_data.email)
        if not user or not verify_password(login_data.password, user.password_hash):
            logger.warning("Failed login attempt: %s", login_data.email)
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
        access_token = create_access_token(data={"sub": user.id})
        logger.info("User logged in: id=%s email=%s", user.id, user.email)
        return Token(access_token=access_token)
