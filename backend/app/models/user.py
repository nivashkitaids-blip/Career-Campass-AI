from sqlalchemy import Column, Integer, String, Boolean

from app.database.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String, nullable=False)

    email = Column(String, unique=True, nullable=False)

    password = Column(String, nullable=False)

    role = Column(String, default="student")

    is_verified = Column(Boolean, default=False)

    stage = Column(String, default="student")

    education = Column(String, default="")

    bio = Column(String, default="")

    skills = Column(String, default="[]")

    interests = Column(String, default="[]")