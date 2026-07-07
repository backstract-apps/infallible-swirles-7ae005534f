from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class StudyExams(BaseModel):
    subject_id: int
    exam_title: str
    exam_date_dt: Any
    preparation_notes: Optional[str]=None
    preparation_status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStudyExams(BaseModel):
    subject_id: int
    exam_title: str
    exam_date_dt: Any
    preparation_notes: Optional[str]=None
    preparation_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyPomodoroLogs(BaseModel):
    subject_id: int
    started_at_dt: Any
    duration_minutes: int
    break_duration_minutes: Optional[Union[int, float]]=None
    completed_cycles: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStudyPomodoroLogs(BaseModel):
    subject_id: int
    started_at_dt: Any
    duration_minutes: int
    break_duration_minutes: Optional[Union[int, float]]=None
    completed_cycles: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyScheduleItems(BaseModel):
    subject_id: int
    item_title: str
    start_time_dt: Any
    end_time_dt: Any
    is_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStudyScheduleItems(BaseModel):
    subject_id: int
    item_title: str
    start_time_dt: Any
    end_time_dt: Any
    is_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudySubjects(BaseModel):
    user_id: int
    subject_name: str
    color_hex: Optional[str]=None
    icon: Optional[str]=None
    target_hours: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStudySubjects(BaseModel):
    user_id: int
    subject_name: str
    color_hex: Optional[str]=None
    icon: Optional[str]=None
    target_hours: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostStudyExams(BaseModel):
    subject_id: Union[int, float] = Field(...)
    exam_title: str = Field(..., max_length=100)
    exam_date_dt: str = Field(..., max_length=100)
    preparation_notes: Optional[str]=None
    preparation_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyExamsId(BaseModel):
    id: str = Field(..., max_length=100)
    subject_id: Union[int, float] = Field(...)
    exam_title: str = Field(..., max_length=100)
    exam_date_dt: str = Field(..., max_length=100)
    preparation_notes: Optional[str]=None
    preparation_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyScheduleItems(BaseModel):
    subject_id: Union[int, float] = Field(...)
    item_title: str = Field(..., max_length=100)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    is_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyScheduleItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    subject_id: Union[int, float] = Field(...)
    item_title: str = Field(..., max_length=100)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    is_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudySubjects(BaseModel):
    user_id: Union[int, float] = Field(...)
    subject_name: str = Field(..., max_length=100)
    color_hex: Optional[str]=None
    icon: Optional[str]=None
    target_hours: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudySubjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    subject_name: str = Field(..., max_length=100)
    color_hex: Optional[str]=None
    icon: Optional[str]=None
    target_hours: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyPomodoroLogs(BaseModel):
    subject_id: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    duration_minutes: Union[int, float] = Field(...)
    break_duration_minutes: Optional[Union[int, float]]=None
    completed_cycles: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyPomodoroLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    subject_id: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    duration_minutes: Union[int, float] = Field(...)
    break_duration_minutes: Optional[Union[int, float]]=None
    completed_cycles: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStudyExamsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_exams_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyExamsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_exams_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyScheduleItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_schedule_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudySubjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudySubjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyPomodoroLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_pomodoro_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyPomodoroLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_pomodoro_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyScheduleItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_schedule_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
