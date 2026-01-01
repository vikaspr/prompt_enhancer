"""
PostgreSQL client for metadata storage
"""
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from typing import Optional, Dict, Any
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()

class PromptSession(Base):
    __tablename__ = "prompt_sessions"
    
    id = Column(String, primary_key=True)
    user_input = Column(Text)
    generated_prompts = Column(JSON)
    graph_structure = Column(JSON)
    session_metadata = Column(JSON)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PostgresClient:
    def __init__(self):
        self.engine = create_engine(settings.DATABASE_URL)
        self.SessionLocal = sessionmaker(bind=self.engine)
        Base.metadata.create_all(self.engine)
    
    def create_session(self, session_id: str, user_input: str, **kwargs) -> bool:
        """Create a new prompt session"""
        session = self.SessionLocal()
        try:
            prompt_session = PromptSession(
                id=session_id,
                user_input=user_input,
                generated_prompts=kwargs.get("generated_prompts"),
                graph_structure=kwargs.get("graph_structure"),
                session_metadata=kwargs.get("metadata", {})
            )
            session.add(prompt_session)
            session.commit()
            return True
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a prompt session"""
        session = self.SessionLocal()
        try:
            prompt_session = session.query(PromptSession).filter_by(id=session_id).first()
            if prompt_session:
                return {
                    "id": prompt_session.id,
                    "user_input": prompt_session.user_input,
                    "generated_prompts": prompt_session.generated_prompts,
                    "graph_structure": prompt_session.graph_structure,
                    "metadata": prompt_session.session_metadata,  # Map back to 'metadata' in response
                    "created_at": prompt_session.created_at.isoformat() if prompt_session.created_at else None,
                    "updated_at": prompt_session.updated_at.isoformat() if prompt_session.updated_at else None
                }
            return None
        except Exception as e:
            logger.error(f"Error retrieving session: {e}")
            return None
        finally:
            session.close()
    
    def update_session(self, session_id: str, **kwargs) -> bool:
        """Update a prompt session"""
        session = self.SessionLocal()
        try:
            prompt_session = session.query(PromptSession).filter_by(id=session_id).first()
            if prompt_session:
                for key, value in kwargs.items():
                    if hasattr(prompt_session, key):
                        setattr(prompt_session, key, value)
                session.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Error updating session: {e}")
            session.rollback()
            return False
        finally:
            session.close()

