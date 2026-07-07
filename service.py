from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_study_exams(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyExams)

    study_exams_all = query.all()
    study_exams_all = (
        [new_data.to_dict() for new_data in study_exams_all]
        if study_exams_all
        else study_exams_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_exams_all": study_exams_all},
    }
    return res


async def get_study_exams_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyExams)
    query = query.filter(and_(models.StudyExams.id == id))

    study_exams_one = query.first()

    study_exams_one = (
        (
            study_exams_one.to_dict()
            if hasattr(study_exams_one, "to_dict")
            else vars(study_exams_one)
        )
        if study_exams_one
        else study_exams_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_exams_one": study_exams_one},
    }
    return res


async def post_study_exams(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyExams,
):
    subject_id: Union[int, float] = raw_data.subject_id
    exam_title: str = raw_data.exam_title
    exam_date_dt: str = convert_to_datetime(raw_data.exam_date_dt)
    preparation_notes: str = raw_data.preparation_notes
    preparation_status: str = raw_data.preparation_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "exam_title": exam_title,
        "subject_id": subject_id,
        "exam_date_dt": exam_date_dt,
        "created_at_dt": created_at_dt,
        "preparation_notes": preparation_notes,
        "preparation_status": preparation_status,
    }
    new_study_exams = models.StudyExams(**record_to_be_added)
    db.add(new_study_exams)
    db.commit()
    db.refresh(new_study_exams)
    study_exams_inserted_record = new_study_exams.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_exams_inserted_record": study_exams_inserted_record},
    }
    return res


async def put_study_exams_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyExamsId,
):
    id: str = raw_data.id
    subject_id: Union[int, float] = raw_data.subject_id
    exam_title: str = raw_data.exam_title
    exam_date_dt: str = convert_to_datetime(raw_data.exam_date_dt)
    preparation_notes: str = raw_data.preparation_notes
    preparation_status: str = raw_data.preparation_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudyExams)
    query = query.filter(and_(models.StudyExams.id == id))
    study_exams_edited_record = query.first()

    if study_exams_edited_record:
        for key, value in {
            "id": id,
            "exam_title": exam_title,
            "subject_id": subject_id,
            "exam_date_dt": exam_date_dt,
            "created_at_dt": created_at_dt,
            "preparation_notes": preparation_notes,
            "preparation_status": preparation_status,
        }.items():
            setattr(study_exams_edited_record, key, value)

        db.commit()

        db.refresh(study_exams_edited_record)

        study_exams_edited_record = (
            study_exams_edited_record.to_dict()
            if hasattr(study_exams_edited_record, "to_dict")
            else vars(study_exams_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_exams_edited_record": study_exams_edited_record},
    }
    return res


async def delete_study_exams_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyExams)
    query = query.filter(and_(models.StudyExams.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_exams_deleted = record_to_delete.to_dict()
    else:
        study_exams_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_exams_deleted": study_exams_deleted},
    }
    return res


async def get_study_schedule_items(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyScheduleItems)

    study_schedule_items_all = query.all()
    study_schedule_items_all = (
        [new_data.to_dict() for new_data in study_schedule_items_all]
        if study_schedule_items_all
        else study_schedule_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_schedule_items_all": study_schedule_items_all},
    }
    return res


async def get_study_schedule_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyScheduleItems)
    query = query.filter(and_(models.StudyScheduleItems.id == id))

    study_schedule_items_one = query.first()

    study_schedule_items_one = (
        (
            study_schedule_items_one.to_dict()
            if hasattr(study_schedule_items_one, "to_dict")
            else vars(study_schedule_items_one)
        )
        if study_schedule_items_one
        else study_schedule_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_schedule_items_one": study_schedule_items_one},
    }
    return res


async def post_study_schedule_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyScheduleItems,
):
    subject_id: Union[int, float] = raw_data.subject_id
    item_title: str = raw_data.item_title
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "item_title": item_title,
        "subject_id": subject_id,
        "end_time_dt": end_time_dt,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "start_time_dt": start_time_dt,
    }
    new_study_schedule_items = models.StudyScheduleItems(**record_to_be_added)
    db.add(new_study_schedule_items)
    db.commit()
    db.refresh(new_study_schedule_items)
    study_schedule_items_inserted_record = new_study_schedule_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "study_schedule_items_inserted_record": study_schedule_items_inserted_record
        },
    }
    return res


async def put_study_schedule_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyScheduleItemsId,
):
    id: str = raw_data.id
    subject_id: Union[int, float] = raw_data.subject_id
    item_title: str = raw_data.item_title
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudyScheduleItems)
    query = query.filter(and_(models.StudyScheduleItems.id == id))
    study_schedule_items_edited_record = query.first()

    if study_schedule_items_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "item_title": item_title,
            "subject_id": subject_id,
            "end_time_dt": end_time_dt,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "start_time_dt": start_time_dt,
        }.items():
            setattr(study_schedule_items_edited_record, key, value)

        db.commit()

        db.refresh(study_schedule_items_edited_record)

        study_schedule_items_edited_record = (
            study_schedule_items_edited_record.to_dict()
            if hasattr(study_schedule_items_edited_record, "to_dict")
            else vars(study_schedule_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "study_schedule_items_edited_record": study_schedule_items_edited_record
        },
    }
    return res


async def get_study_subjects(
    request: Request,
    db: Session,
):

    query = db.query(models.StudySubjects)

    study_subjects_all = query.all()
    study_subjects_all = (
        [new_data.to_dict() for new_data in study_subjects_all]
        if study_subjects_all
        else study_subjects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_subjects_all": study_subjects_all},
    }
    return res


async def get_study_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySubjects)
    query = query.filter(and_(models.StudySubjects.id == id))

    study_subjects_one = query.first()

    study_subjects_one = (
        (
            study_subjects_one.to_dict()
            if hasattr(study_subjects_one, "to_dict")
            else vars(study_subjects_one)
        )
        if study_subjects_one
        else study_subjects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_subjects_one": study_subjects_one},
    }
    return res


async def post_study_subjects(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudySubjects,
):
    user_id: Union[int, float] = raw_data.user_id
    subject_name: str = raw_data.subject_name
    color_hex: str = raw_data.color_hex
    icon: str = raw_data.icon
    target_hours: Union[int, float] = raw_data.target_hours
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon": icon,
        "user_id": user_id,
        "color_hex": color_hex,
        "subject_name": subject_name,
        "target_hours": target_hours,
        "created_at_dt": created_at_dt,
    }
    new_study_subjects = models.StudySubjects(**record_to_be_added)
    db.add(new_study_subjects)
    db.commit()
    db.refresh(new_study_subjects)
    study_subjects_inserted_record = new_study_subjects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_subjects_inserted_record": study_subjects_inserted_record},
    }
    return res


async def put_study_subjects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudySubjectsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subject_name: str = raw_data.subject_name
    color_hex: str = raw_data.color_hex
    icon: str = raw_data.icon
    target_hours: Union[int, float] = raw_data.target_hours
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudySubjects)
    query = query.filter(and_(models.StudySubjects.id == id))
    study_subjects_edited_record = query.first()

    if study_subjects_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "user_id": user_id,
            "color_hex": color_hex,
            "subject_name": subject_name,
            "target_hours": target_hours,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(study_subjects_edited_record, key, value)

        db.commit()

        db.refresh(study_subjects_edited_record)

        study_subjects_edited_record = (
            study_subjects_edited_record.to_dict()
            if hasattr(study_subjects_edited_record, "to_dict")
            else vars(study_subjects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_subjects_edited_record": study_subjects_edited_record},
    }
    return res


async def delete_study_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySubjects)
    query = query.filter(and_(models.StudySubjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_subjects_deleted = record_to_delete.to_dict()
    else:
        study_subjects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_subjects_deleted": study_subjects_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_study_pomodoro_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyPomodoroLogs)

    study_pomodoro_logs_all = query.all()
    study_pomodoro_logs_all = (
        [new_data.to_dict() for new_data in study_pomodoro_logs_all]
        if study_pomodoro_logs_all
        else study_pomodoro_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_pomodoro_logs_all": study_pomodoro_logs_all},
    }
    return res


async def get_study_pomodoro_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPomodoroLogs)
    query = query.filter(and_(models.StudyPomodoroLogs.id == id))

    study_pomodoro_logs_one = query.first()

    study_pomodoro_logs_one = (
        (
            study_pomodoro_logs_one.to_dict()
            if hasattr(study_pomodoro_logs_one, "to_dict")
            else vars(study_pomodoro_logs_one)
        )
        if study_pomodoro_logs_one
        else study_pomodoro_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_pomodoro_logs_one": study_pomodoro_logs_one},
    }
    return res


async def post_study_pomodoro_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyPomodoroLogs,
):
    subject_id: Union[int, float] = raw_data.subject_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    break_duration_minutes: Union[int, float] = raw_data.break_duration_minutes
    completed_cycles: Union[int, float] = raw_data.completed_cycles
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "subject_id": subject_id,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "completed_cycles": completed_cycles,
        "duration_minutes": duration_minutes,
        "break_duration_minutes": break_duration_minutes,
    }
    new_study_pomodoro_logs = models.StudyPomodoroLogs(**record_to_be_added)
    db.add(new_study_pomodoro_logs)
    db.commit()
    db.refresh(new_study_pomodoro_logs)
    study_pomodoro_logs_inserted_record = new_study_pomodoro_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "study_pomodoro_logs_inserted_record": study_pomodoro_logs_inserted_record
        },
    }
    return res


async def put_study_pomodoro_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyPomodoroLogsId,
):
    id: str = raw_data.id
    subject_id: Union[int, float] = raw_data.subject_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    break_duration_minutes: Union[int, float] = raw_data.break_duration_minutes
    completed_cycles: Union[int, float] = raw_data.completed_cycles
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudyPomodoroLogs)
    query = query.filter(and_(models.StudyPomodoroLogs.id == id))
    study_pomodoro_logs_edited_record = query.first()

    if study_pomodoro_logs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "subject_id": subject_id,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "completed_cycles": completed_cycles,
            "duration_minutes": duration_minutes,
            "break_duration_minutes": break_duration_minutes,
        }.items():
            setattr(study_pomodoro_logs_edited_record, key, value)

        db.commit()

        db.refresh(study_pomodoro_logs_edited_record)

        study_pomodoro_logs_edited_record = (
            study_pomodoro_logs_edited_record.to_dict()
            if hasattr(study_pomodoro_logs_edited_record, "to_dict")
            else vars(study_pomodoro_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "study_pomodoro_logs_edited_record": study_pomodoro_logs_edited_record
        },
    }
    return res


async def delete_study_pomodoro_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyPomodoroLogs)
    query = query.filter(and_(models.StudyPomodoroLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_pomodoro_logs_deleted = record_to_delete.to_dict()
    else:
        study_pomodoro_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_pomodoro_logs_deleted": study_pomodoro_logs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0wOTg1QG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICI3MjQ1MmNkNmFkOWY0MTdjOWM3YTNkMDY1NzhmYTI3MCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI3MjQ1MmNkNmFkOWY0MTdjOWM3YTNkMDY1NzhmYTI3MCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NDAwNzgwOSwgImV4cGlyeV90aW1lIjogMTc4NDAwNzgwOX2whpAdHVK8nQE4ts_3MCOy8Zi8QfIqLyTKnyUbJxElQ3WUqjlS09oBpARqYkYrhj007ngl-4cj_Ry-h4Ls4PgC",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_3b16000b08e845eb9a057921fe446fad",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_study_schedule_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyScheduleItems)
    query = query.filter(and_(models.StudyScheduleItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_schedule_items_deleted = record_to_delete.to_dict()
    else:
        study_schedule_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_schedule_items_deleted": study_schedule_items_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """NX045Fy8B_2wtHsur0D3AXsMuQ_5flTWMvIkiHWt4-o="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """NX045Fy8B_2wtHsur0D3AXsMuQ_5flTWMvIkiHWt4-o=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """NX045Fy8B_2wtHsur0D3AXsMuQ_5flTWMvIkiHWt4-o="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res
