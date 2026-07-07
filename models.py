from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class StudyExams(Base):
    __tablename__ = "study_exams"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subject_id = Column(Integer)
    exam_title = Column(String)
    exam_date_dt = Column(DateTime, server_default=text_sql("now()"))
    preparation_notes = Column(String, nullable=True)
    preparation_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudyPomodoroLogs(Base):
    __tablename__ = "study_pomodoro_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subject_id = Column(Integer)
    started_at_dt = Column(DateTime, server_default=text_sql("now()"))
    duration_minutes = Column(Integer)
    break_duration_minutes = Column(Integer, nullable=True)
    completed_cycles = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudyScheduleItems(Base):
    __tablename__ = "study_schedule_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subject_id = Column(Integer)
    item_title = Column(String)
    start_time_dt = Column(DateTime, server_default=text_sql("now()"))
    end_time_dt = Column(DateTime, server_default=text_sql("now()"))
    is_completed = Column(Integer, nullable=True)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudySubjects(Base):
    __tablename__ = "study_subjects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    subject_name = Column(String)
    color_hex = Column(String, nullable=True)
    icon = Column(String, nullable=True)
    target_hours = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


