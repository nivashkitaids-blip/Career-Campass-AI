from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base

class Aptitude(Base):
    __tablename__ = "aptitudes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    score = Column(Integer, default=0)
    quantitative = Column(Integer, default=0)
    logical = Column(Integer, default=0)
    verbal = Column(Integer, default=0)
    percentile = Column(String, default="0th")
