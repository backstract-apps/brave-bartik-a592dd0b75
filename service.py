from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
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
    meta = store.create_session(title=body)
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


async def get_otp_verifications(request: Request, db: Session):

    query = db.query(models.OtpVerifications)

    otp_verifications_all = query.all()
    otp_verifications_all = (
        [new_data.to_dict() for new_data in otp_verifications_all]
        if otp_verifications_all
        else otp_verifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_all": otp_verifications_all},
    }
    return res


async def get_ghost_experiences(request: Request, db: Session):

    query = db.query(models.GhostExperiences)

    ghost_experiences_all = query.all()
    ghost_experiences_all = (
        [new_data.to_dict() for new_data in ghost_experiences_all]
        if ghost_experiences_all
        else ghost_experiences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_experiences_all": ghost_experiences_all},
    }
    return res


async def get_hotel_sighting_reports(request: Request, db: Session):

    query = db.query(models.HotelSightingReports)

    hotel_sighting_reports_all = query.all()
    hotel_sighting_reports_all = (
        [new_data.to_dict() for new_data in hotel_sighting_reports_all]
        if hotel_sighting_reports_all
        else hotel_sighting_reports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_sighting_reports_all": hotel_sighting_reports_all},
    }
    return res


async def get_hotel_sighting_reports_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HotelSightingReports)
    query = query.filter(and_(models.HotelSightingReports.id == id))

    hotel_sighting_reports_one = query.first()

    hotel_sighting_reports_one = (
        (
            hotel_sighting_reports_one.to_dict()
            if hasattr(hotel_sighting_reports_one, "to_dict")
            else vars(hotel_sighting_reports_one)
        )
        if hotel_sighting_reports_one
        else hotel_sighting_reports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_sighting_reports_one": hotel_sighting_reports_one},
    }
    return res


async def post_hotel_sighting_reports(
    request: Request,
    db: Session,
    raw_data: schemas.PostHotelSightingReports,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    sighting_text: str = raw_data.sighting_text
    reported_by: str = raw_data.reported_by
    reported_date: str = convert_to_datetime(raw_data.reported_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "hotel_id": hotel_id,
        "reported_by": reported_by,
        "created_at_dt": created_at_dt,
        "reported_date": reported_date,
        "sighting_text": sighting_text,
    }
    new_hotel_sighting_reports = models.HotelSightingReports(**record_to_be_added)
    db.add(new_hotel_sighting_reports)
    db.commit()
    db.refresh(new_hotel_sighting_reports)
    hotel_sighting_reports_inserted_record = new_hotel_sighting_reports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hotel_sighting_reports_inserted_record": hotel_sighting_reports_inserted_record
        },
    }
    return res


async def get_hotel_categories(request: Request, db: Session):

    query = db.query(models.HotelCategories)

    hotel_categories_all = query.all()
    hotel_categories_all = (
        [new_data.to_dict() for new_data in hotel_categories_all]
        if hotel_categories_all
        else hotel_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_categories_all": hotel_categories_all},
    }
    return res


async def get_hotel_categories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.HotelCategories)
    query = query.filter(and_(models.HotelCategories.id == id))

    hotel_categories_one = query.first()

    hotel_categories_one = (
        (
            hotel_categories_one.to_dict()
            if hasattr(hotel_categories_one, "to_dict")
            else vars(hotel_categories_one)
        )
        if hotel_categories_one
        else hotel_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_categories_one": hotel_categories_one},
    }
    return res


async def get_hotel_category_map(request: Request, db: Session):

    query = db.query(models.HotelCategoryMap)

    hotel_category_map_all = query.all()
    hotel_category_map_all = (
        [new_data.to_dict() for new_data in hotel_category_map_all]
        if hotel_category_map_all
        else hotel_category_map_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_category_map_all": hotel_category_map_all},
    }
    return res


async def get_hotel_category_map_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HotelCategoryMap)
    query = query.filter(and_(models.HotelCategoryMap.id == id))

    hotel_category_map_one = query.first()

    hotel_category_map_one = (
        (
            hotel_category_map_one.to_dict()
            if hasattr(hotel_category_map_one, "to_dict")
            else vars(hotel_category_map_one)
        )
        if hotel_category_map_one
        else hotel_category_map_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_category_map_one": hotel_category_map_one},
    }
    return res


async def get_scene_choices(request: Request, db: Session):

    query = db.query(models.SceneChoices)

    scene_choices_all = query.all()
    scene_choices_all = (
        [new_data.to_dict() for new_data in scene_choices_all]
        if scene_choices_all
        else scene_choices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_choices_all": scene_choices_all},
    }
    return res


async def put_hotel_sighting_reports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHotelSightingReportsId,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    sighting_text: str = raw_data.sighting_text
    reported_by: str = raw_data.reported_by
    reported_date: str = convert_to_datetime(raw_data.reported_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HotelSightingReports)
    query = query.filter(and_(models.HotelSightingReports.id == id))
    hotel_sighting_reports_edited_record = query.first()

    if hotel_sighting_reports_edited_record:
        for key, value in {
            "id": id,
            "hotel_id": hotel_id,
            "reported_by": reported_by,
            "created_at_dt": created_at_dt,
            "reported_date": reported_date,
            "sighting_text": sighting_text,
        }.items():
            setattr(hotel_sighting_reports_edited_record, key, value)

        db.commit()

        db.refresh(hotel_sighting_reports_edited_record)

        hotel_sighting_reports_edited_record = (
            hotel_sighting_reports_edited_record.to_dict()
            if hasattr(hotel_sighting_reports_edited_record, "to_dict")
            else vars(hotel_sighting_reports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hotel_sighting_reports_edited_record": hotel_sighting_reports_edited_record
        },
    }
    return res


async def delete_hotel_sighting_reports_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HotelSightingReports)
    query = query.filter(and_(models.HotelSightingReports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hotel_sighting_reports_deleted = record_to_delete.to_dict()
    else:
        hotel_sighting_reports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_sighting_reports_deleted": hotel_sighting_reports_deleted},
    }
    return res


async def get_haunted_hotels(request: Request, db: Session):

    query = db.query(models.HauntedHotels)

    haunted_hotels_all = query.all()
    haunted_hotels_all = (
        [new_data.to_dict() for new_data in haunted_hotels_all]
        if haunted_hotels_all
        else haunted_hotels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"haunted_hotels_all": haunted_hotels_all},
    }
    return res


async def get_scene_choices_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.SceneChoices)
    query = query.filter(and_(models.SceneChoices.id == id))

    scene_choices_one = query.first()

    scene_choices_one = (
        (
            scene_choices_one.to_dict()
            if hasattr(scene_choices_one, "to_dict")
            else vars(scene_choices_one)
        )
        if scene_choices_one
        else scene_choices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_choices_one": scene_choices_one},
    }
    return res


async def post_scene_choices(
    request: Request,
    db: Session,
    raw_data: schemas.PostSceneChoices,
):
    id: Union[int, float] = raw_data.id
    scene_id: Union[int, float] = raw_data.scene_id
    choice_text: str = raw_data.choice_text
    next_scene_id: Union[int, float] = raw_data.next_scene_id
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "id": id,
        "scene_id": scene_id,
        "sort_order": sort_order,
        "choice_text": choice_text,
        "next_scene_id": next_scene_id,
    }
    new_scene_choices = models.SceneChoices(**record_to_be_added)
    db.add(new_scene_choices)
    db.commit()
    db.refresh(new_scene_choices)
    scene_choices_inserted_record = new_scene_choices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_choices_inserted_record": scene_choices_inserted_record},
    }
    return res


async def put_scene_choices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSceneChoicesId,
):
    id: Union[int, float] = raw_data.id
    scene_id: Union[int, float] = raw_data.scene_id
    choice_text: str = raw_data.choice_text
    next_scene_id: Union[int, float] = raw_data.next_scene_id
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.SceneChoices)
    query = query.filter(and_(models.SceneChoices.id == id))
    scene_choices_edited_record = query.first()

    if scene_choices_edited_record:
        for key, value in {
            "id": id,
            "scene_id": scene_id,
            "sort_order": sort_order,
            "choice_text": choice_text,
            "next_scene_id": next_scene_id,
        }.items():
            setattr(scene_choices_edited_record, key, value)

        db.commit()

        db.refresh(scene_choices_edited_record)

        scene_choices_edited_record = (
            scene_choices_edited_record.to_dict()
            if hasattr(scene_choices_edited_record, "to_dict")
            else vars(scene_choices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_choices_edited_record": scene_choices_edited_record},
    }
    return res


async def delete_scene_choices_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.SceneChoices)
    query = query.filter(and_(models.SceneChoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scene_choices_deleted = record_to_delete.to_dict()
    else:
        scene_choices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_choices_deleted": scene_choices_deleted},
    }
    return res


async def get_otp_verifications_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    otp_verifications_one = query.first()

    otp_verifications_one = (
        (
            otp_verifications_one.to_dict()
            if hasattr(otp_verifications_one, "to_dict")
            else vars(otp_verifications_one)
        )
        if otp_verifications_one
        else otp_verifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_one": otp_verifications_one},
    }
    return res


async def post_otp_verifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostOtpVerifications,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    otp_code: str = raw_data.otp_code
    otp_purpose: str = raw_data.otp_purpose
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "is_used": is_used,
        "user_id": user_id,
        "otp_code": otp_code,
        "otp_purpose": otp_purpose,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_otp_verifications = models.OtpVerifications(**record_to_be_added)
    db.add(new_otp_verifications)
    db.commit()
    db.refresh(new_otp_verifications)
    otp_verifications_inserted_record = new_otp_verifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "otp_verifications_inserted_record": otp_verifications_inserted_record
        },
    }
    return res


async def put_otp_verifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOtpVerificationsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    otp_code: str = raw_data.otp_code
    otp_purpose: str = raw_data.otp_purpose
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))
    otp_verifications_edited_record = query.first()

    if otp_verifications_edited_record:
        for key, value in {
            "id": id,
            "is_used": is_used,
            "user_id": user_id,
            "otp_code": otp_code,
            "otp_purpose": otp_purpose,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(otp_verifications_edited_record, key, value)

        db.commit()

        db.refresh(otp_verifications_edited_record)

        otp_verifications_edited_record = (
            otp_verifications_edited_record.to_dict()
            if hasattr(otp_verifications_edited_record, "to_dict")
            else vars(otp_verifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_edited_record": otp_verifications_edited_record},
    }
    return res


async def delete_otp_verifications_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        otp_verifications_deleted = record_to_delete.to_dict()
    else:
        otp_verifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_deleted": otp_verifications_deleted},
    }
    return res


async def get_user_badges(request: Request, db: Session):

    query = db.query(models.UserBadges)

    user_badges_all = query.all()
    user_badges_all = (
        [new_data.to_dict() for new_data in user_badges_all]
        if user_badges_all
        else user_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_all": user_badges_all},
    }
    return res


async def post_hotel_category_map(
    request: Request,
    db: Session,
    raw_data: schemas.PostHotelCategoryMap,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    category_id: Union[int, float] = raw_data.category_id

    record_to_be_added = {"id": id, "hotel_id": hotel_id, "category_id": category_id}
    new_hotel_category_map = models.HotelCategoryMap(**record_to_be_added)
    db.add(new_hotel_category_map)
    db.commit()
    db.refresh(new_hotel_category_map)
    hotel_category_map_inserted_record = new_hotel_category_map.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hotel_category_map_inserted_record": hotel_category_map_inserted_record
        },
    }
    return res


async def put_hotel_category_map_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHotelCategoryMapId,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    category_id: Union[int, float] = raw_data.category_id

    query = db.query(models.HotelCategoryMap)
    query = query.filter(and_(models.HotelCategoryMap.id == id))
    hotel_category_map_edited_record = query.first()

    if hotel_category_map_edited_record:
        for key, value in {
            "id": id,
            "hotel_id": hotel_id,
            "category_id": category_id,
        }.items():
            setattr(hotel_category_map_edited_record, key, value)

        db.commit()

        db.refresh(hotel_category_map_edited_record)

        hotel_category_map_edited_record = (
            hotel_category_map_edited_record.to_dict()
            if hasattr(hotel_category_map_edited_record, "to_dict")
            else vars(hotel_category_map_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_category_map_edited_record": hotel_category_map_edited_record},
    }
    return res


async def delete_hotel_category_map_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HotelCategoryMap)
    query = query.filter(and_(models.HotelCategoryMap.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hotel_category_map_deleted = record_to_delete.to_dict()
    else:
        hotel_category_map_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_category_map_deleted": hotel_category_map_deleted},
    }
    return res


async def post_hotel_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostHotelCategories,
):
    id: Union[int, float] = raw_data.id
    category_name: str = raw_data.category_name
    category_slug: str = raw_data.category_slug
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "description": description,
        "category_name": category_name,
        "category_slug": category_slug,
        "created_at_dt": created_at_dt,
    }
    new_hotel_categories = models.HotelCategories(**record_to_be_added)
    db.add(new_hotel_categories)
    db.commit()
    db.refresh(new_hotel_categories)
    hotel_categories_inserted_record = new_hotel_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_categories_inserted_record": hotel_categories_inserted_record},
    }
    return res


async def put_hotel_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHotelCategoriesId,
):
    id: Union[int, float] = raw_data.id
    category_name: str = raw_data.category_name
    category_slug: str = raw_data.category_slug
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HotelCategories)
    query = query.filter(and_(models.HotelCategories.id == id))
    hotel_categories_edited_record = query.first()

    if hotel_categories_edited_record:
        for key, value in {
            "id": id,
            "description": description,
            "category_name": category_name,
            "category_slug": category_slug,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hotel_categories_edited_record, key, value)

        db.commit()

        db.refresh(hotel_categories_edited_record)

        hotel_categories_edited_record = (
            hotel_categories_edited_record.to_dict()
            if hasattr(hotel_categories_edited_record, "to_dict")
            else vars(hotel_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_categories_edited_record": hotel_categories_edited_record},
    }
    return res


async def delete_hotel_categories_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HotelCategories)
    query = query.filter(and_(models.HotelCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hotel_categories_deleted = record_to_delete.to_dict()
    else:
        hotel_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_categories_deleted": hotel_categories_deleted},
    }
    return res


async def get_ghost_experiences_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.GhostExperiences)
    query = query.filter(and_(models.GhostExperiences.id == id))

    ghost_experiences_one = query.first()

    ghost_experiences_one = (
        (
            ghost_experiences_one.to_dict()
            if hasattr(ghost_experiences_one, "to_dict")
            else vars(ghost_experiences_one)
        )
        if ghost_experiences_one
        else ghost_experiences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_experiences_one": ghost_experiences_one},
    }
    return res


async def post_ghost_experiences(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostExperiences,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    user_id: Union[int, float] = raw_data.user_id
    experience_template_id: Union[int, float] = raw_data.experience_template_id
    outcome: str = raw_data.outcome
    scenes_completed: Union[int, float] = raw_data.scenes_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "outcome": outcome,
        "user_id": user_id,
        "hotel_id": hotel_id,
        "created_at_dt": created_at_dt,
        "scenes_completed": scenes_completed,
        "experience_template_id": experience_template_id,
    }
    new_ghost_experiences = models.GhostExperiences(**record_to_be_added)
    db.add(new_ghost_experiences)
    db.commit()
    db.refresh(new_ghost_experiences)
    ghost_experiences_inserted_record = new_ghost_experiences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ghost_experiences_inserted_record": ghost_experiences_inserted_record
        },
    }
    return res


async def put_ghost_experiences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostExperiencesId,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    user_id: Union[int, float] = raw_data.user_id
    experience_template_id: Union[int, float] = raw_data.experience_template_id
    outcome: str = raw_data.outcome
    scenes_completed: Union[int, float] = raw_data.scenes_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GhostExperiences)
    query = query.filter(and_(models.GhostExperiences.id == id))
    ghost_experiences_edited_record = query.first()

    if ghost_experiences_edited_record:
        for key, value in {
            "id": id,
            "outcome": outcome,
            "user_id": user_id,
            "hotel_id": hotel_id,
            "created_at_dt": created_at_dt,
            "scenes_completed": scenes_completed,
            "experience_template_id": experience_template_id,
        }.items():
            setattr(ghost_experiences_edited_record, key, value)

        db.commit()

        db.refresh(ghost_experiences_edited_record)

        ghost_experiences_edited_record = (
            ghost_experiences_edited_record.to_dict()
            if hasattr(ghost_experiences_edited_record, "to_dict")
            else vars(ghost_experiences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_experiences_edited_record": ghost_experiences_edited_record},
    }
    return res


async def delete_ghost_experiences_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.GhostExperiences)
    query = query.filter(and_(models.GhostExperiences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghost_experiences_deleted = record_to_delete.to_dict()
    else:
        ghost_experiences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_experiences_deleted": ghost_experiences_deleted},
    }
    return res


async def get_ghost_experience_templates(request: Request, db: Session):

    query = db.query(models.GhostExperienceTemplates)

    ghost_experience_templates_all = query.all()
    ghost_experience_templates_all = (
        [new_data.to_dict() for new_data in ghost_experience_templates_all]
        if ghost_experience_templates_all
        else ghost_experience_templates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_experience_templates_all": ghost_experience_templates_all},
    }
    return res


async def get_ghost_experience_templates_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.GhostExperienceTemplates)
    query = query.filter(and_(models.GhostExperienceTemplates.id == id))

    ghost_experience_templates_one = query.first()

    ghost_experience_templates_one = (
        (
            ghost_experience_templates_one.to_dict()
            if hasattr(ghost_experience_templates_one, "to_dict")
            else vars(ghost_experience_templates_one)
        )
        if ghost_experience_templates_one
        else ghost_experience_templates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_experience_templates_one": ghost_experience_templates_one},
    }
    return res


async def post_ghost_experience_templates(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostExperienceTemplates,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    title: str = raw_data.title
    intro_text: str = raw_data.intro_text
    difficulty_level: str = raw_data.difficulty_level
    ambient_audio_url: str = raw_data.ambient_audio_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "title": title,
        "hotel_id": hotel_id,
        "is_active": is_active,
        "intro_text": intro_text,
        "created_at_dt": created_at_dt,
        "difficulty_level": difficulty_level,
        "ambient_audio_url": ambient_audio_url,
    }
    new_ghost_experience_templates = models.GhostExperienceTemplates(
        **record_to_be_added
    )
    db.add(new_ghost_experience_templates)
    db.commit()
    db.refresh(new_ghost_experience_templates)
    ghost_experience_templates_inserted_record = (
        new_ghost_experience_templates.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ghost_experience_templates_inserted_record": ghost_experience_templates_inserted_record
        },
    }
    return res


async def put_ghost_experience_templates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostExperienceTemplatesId,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    title: str = raw_data.title
    intro_text: str = raw_data.intro_text
    difficulty_level: str = raw_data.difficulty_level
    ambient_audio_url: str = raw_data.ambient_audio_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GhostExperienceTemplates)
    query = query.filter(and_(models.GhostExperienceTemplates.id == id))
    ghost_experience_templates_edited_record = query.first()

    if ghost_experience_templates_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "hotel_id": hotel_id,
            "is_active": is_active,
            "intro_text": intro_text,
            "created_at_dt": created_at_dt,
            "difficulty_level": difficulty_level,
            "ambient_audio_url": ambient_audio_url,
        }.items():
            setattr(ghost_experience_templates_edited_record, key, value)

        db.commit()

        db.refresh(ghost_experience_templates_edited_record)

        ghost_experience_templates_edited_record = (
            ghost_experience_templates_edited_record.to_dict()
            if hasattr(ghost_experience_templates_edited_record, "to_dict")
            else vars(ghost_experience_templates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ghost_experience_templates_edited_record": ghost_experience_templates_edited_record
        },
    }
    return res


async def delete_ghost_experience_templates_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.GhostExperienceTemplates)
    query = query.filter(and_(models.GhostExperienceTemplates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghost_experience_templates_deleted = record_to_delete.to_dict()
    else:
        ghost_experience_templates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ghost_experience_templates_deleted": ghost_experience_templates_deleted
        },
    }
    return res


async def get_profiles(request: Request, db: Session):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "photo_url": photo_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "photo_url": photo_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_haunted_hotels_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.HauntedHotels)
    query = query.filter(and_(models.HauntedHotels.id == id))

    haunted_hotels_one = query.first()

    haunted_hotels_one = (
        (
            haunted_hotels_one.to_dict()
            if hasattr(haunted_hotels_one, "to_dict")
            else vars(haunted_hotels_one)
        )
        if haunted_hotels_one
        else haunted_hotels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"haunted_hotels_one": haunted_hotels_one},
    }
    return res


async def post_haunted_hotels(
    request: Request,
    db: Session,
    raw_data: schemas.PostHauntedHotels,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    city: str = raw_data.city
    state: str = raw_data.state
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    haunting_score: Union[int, float] = raw_data.haunting_score
    ghost_type: str = raw_data.ghost_type
    historical_lore: str = raw_data.historical_lore
    cover_image_url: str = raw_data.cover_image_url
    ambient_audio_url: str = raw_data.ambient_audio_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "city": city,
        "name": name,
        "state": state,
        "latitude": latitude,
        "longitude": longitude,
        "ghost_type": ghost_type,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
        "haunting_score": haunting_score,
        "cover_image_url": cover_image_url,
        "historical_lore": historical_lore,
        "ambient_audio_url": ambient_audio_url,
    }
    new_haunted_hotels = models.HauntedHotels(**record_to_be_added)
    db.add(new_haunted_hotels)
    db.commit()
    db.refresh(new_haunted_hotels)
    haunted_hotels_inserted_record = new_haunted_hotels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"haunted_hotels_inserted_record": haunted_hotels_inserted_record},
    }
    return res


async def put_haunted_hotels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHauntedHotelsId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    city: str = raw_data.city
    state: str = raw_data.state
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    haunting_score: Union[int, float] = raw_data.haunting_score
    ghost_type: str = raw_data.ghost_type
    historical_lore: str = raw_data.historical_lore
    cover_image_url: str = raw_data.cover_image_url
    ambient_audio_url: str = raw_data.ambient_audio_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HauntedHotels)
    query = query.filter(and_(models.HauntedHotels.id == id))
    haunted_hotels_edited_record = query.first()

    if haunted_hotels_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "name": name,
            "state": state,
            "latitude": latitude,
            "longitude": longitude,
            "ghost_type": ghost_type,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
            "haunting_score": haunting_score,
            "cover_image_url": cover_image_url,
            "historical_lore": historical_lore,
            "ambient_audio_url": ambient_audio_url,
        }.items():
            setattr(haunted_hotels_edited_record, key, value)

        db.commit()

        db.refresh(haunted_hotels_edited_record)

        haunted_hotels_edited_record = (
            haunted_hotels_edited_record.to_dict()
            if hasattr(haunted_hotels_edited_record, "to_dict")
            else vars(haunted_hotels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"haunted_hotels_edited_record": haunted_hotels_edited_record},
    }
    return res


async def delete_haunted_hotels_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HauntedHotels)
    query = query.filter(and_(models.HauntedHotels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        haunted_hotels_deleted = record_to_delete.to_dict()
    else:
        haunted_hotels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"haunted_hotels_deleted": haunted_hotels_deleted},
    }
    return res


async def get_ghost_stories(request: Request, db: Session):

    query = db.query(models.GhostStories)

    ghost_stories_all = query.all()
    ghost_stories_all = (
        [new_data.to_dict() for new_data in ghost_stories_all]
        if ghost_stories_all
        else ghost_stories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_stories_all": ghost_stories_all},
    }
    return res


async def get_ghost_stories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.GhostStories)
    query = query.filter(and_(models.GhostStories.id == id))

    ghost_stories_one = query.first()

    ghost_stories_one = (
        (
            ghost_stories_one.to_dict()
            if hasattr(ghost_stories_one, "to_dict")
            else vars(ghost_stories_one)
        )
        if ghost_stories_one
        else ghost_stories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_stories_one": ghost_stories_one},
    }
    return res


async def post_ghost_stories(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostStories,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hotel_id: Union[int, float] = raw_data.hotel_id
    title: str = raw_data.title
    content: str = raw_data.content
    upvotes: Union[int, float] = raw_data.upvotes
    is_verified: Union[int, float] = raw_data.is_verified
    is_approved: Union[int, float] = raw_data.is_approved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "title": title,
        "content": content,
        "upvotes": upvotes,
        "user_id": user_id,
        "hotel_id": hotel_id,
        "is_approved": is_approved,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
    }
    new_ghost_stories = models.GhostStories(**record_to_be_added)
    db.add(new_ghost_stories)
    db.commit()
    db.refresh(new_ghost_stories)
    ghost_stories_inserted_record = new_ghost_stories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_stories_inserted_record": ghost_stories_inserted_record},
    }
    return res


async def put_ghost_stories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostStoriesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hotel_id: Union[int, float] = raw_data.hotel_id
    title: str = raw_data.title
    content: str = raw_data.content
    upvotes: Union[int, float] = raw_data.upvotes
    is_verified: Union[int, float] = raw_data.is_verified
    is_approved: Union[int, float] = raw_data.is_approved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GhostStories)
    query = query.filter(and_(models.GhostStories.id == id))
    ghost_stories_edited_record = query.first()

    if ghost_stories_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "upvotes": upvotes,
            "user_id": user_id,
            "hotel_id": hotel_id,
            "is_approved": is_approved,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(ghost_stories_edited_record, key, value)

        db.commit()

        db.refresh(ghost_stories_edited_record)

        ghost_stories_edited_record = (
            ghost_stories_edited_record.to_dict()
            if hasattr(ghost_stories_edited_record, "to_dict")
            else vars(ghost_stories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_stories_edited_record": ghost_stories_edited_record},
    }
    return res


async def delete_ghost_stories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.GhostStories)
    query = query.filter(and_(models.GhostStories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghost_stories_deleted = record_to_delete.to_dict()
    else:
        ghost_stories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_stories_deleted": ghost_stories_deleted},
    }
    return res


async def get_admin_users(request: Request, db: Session):

    query = db.query(models.AdminUsers)

    admin_users_all = query.all()
    admin_users_all = (
        [new_data.to_dict() for new_data in admin_users_all]
        if admin_users_all
        else admin_users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_users_all": admin_users_all},
    }
    return res


async def get_admin_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.AdminUsers)
    query = query.filter(and_(models.AdminUsers.id == id))

    admin_users_one = query.first()

    admin_users_one = (
        (
            admin_users_one.to_dict()
            if hasattr(admin_users_one, "to_dict")
            else vars(admin_users_one)
        )
        if admin_users_one
        else admin_users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_users_one": admin_users_one},
    }
    return res


async def post_admin_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminUsers,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    granted_at_dt: str = convert_to_datetime(raw_data.granted_at_dt)

    record_to_be_added = {
        "id": id,
        "role": role,
        "user_id": user_id,
        "granted_at_dt": granted_at_dt,
    }
    new_admin_users = models.AdminUsers(**record_to_be_added)
    db.add(new_admin_users)
    db.commit()
    db.refresh(new_admin_users)
    admin_users_inserted_record = new_admin_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_users_inserted_record": admin_users_inserted_record},
    }
    return res


async def put_admin_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminUsersId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    granted_at_dt: str = convert_to_datetime(raw_data.granted_at_dt)

    query = db.query(models.AdminUsers)
    query = query.filter(and_(models.AdminUsers.id == id))
    admin_users_edited_record = query.first()

    if admin_users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "granted_at_dt": granted_at_dt,
        }.items():
            setattr(admin_users_edited_record, key, value)

        db.commit()

        db.refresh(admin_users_edited_record)

        admin_users_edited_record = (
            admin_users_edited_record.to_dict()
            if hasattr(admin_users_edited_record, "to_dict")
            else vars(admin_users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_users_edited_record": admin_users_edited_record},
    }
    return res


async def delete_admin_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.AdminUsers)
    query = query.filter(and_(models.AdminUsers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_users_deleted = record_to_delete.to_dict()
    else:
        admin_users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_users_deleted": admin_users_deleted},
    }
    return res


async def get_notifications(request: Request, db: Session):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
        "related_entity_id": related_entity_id,
        "related_entity_type": related_entity_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
            "related_entity_id": related_entity_id,
            "related_entity_type": related_entity_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_hotel_gallery_images(request: Request, db: Session):

    query = db.query(models.HotelGalleryImages)

    hotel_gallery_images_all = query.all()
    hotel_gallery_images_all = (
        [new_data.to_dict() for new_data in hotel_gallery_images_all]
        if hotel_gallery_images_all
        else hotel_gallery_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_gallery_images_all": hotel_gallery_images_all},
    }
    return res


async def get_hotel_gallery_images_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HotelGalleryImages)
    query = query.filter(and_(models.HotelGalleryImages.id == id))

    hotel_gallery_images_one = query.first()

    hotel_gallery_images_one = (
        (
            hotel_gallery_images_one.to_dict()
            if hasattr(hotel_gallery_images_one, "to_dict")
            else vars(hotel_gallery_images_one)
        )
        if hotel_gallery_images_one
        else hotel_gallery_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_gallery_images_one": hotel_gallery_images_one},
    }
    return res


async def post_hotel_gallery_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostHotelGalleryImages,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "caption": caption,
        "hotel_id": hotel_id,
        "image_url": image_url,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_hotel_gallery_images = models.HotelGalleryImages(**record_to_be_added)
    db.add(new_hotel_gallery_images)
    db.commit()
    db.refresh(new_hotel_gallery_images)
    hotel_gallery_images_inserted_record = new_hotel_gallery_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hotel_gallery_images_inserted_record": hotel_gallery_images_inserted_record
        },
    }
    return res


async def put_hotel_gallery_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHotelGalleryImagesId,
):
    id: Union[int, float] = raw_data.id
    hotel_id: Union[int, float] = raw_data.hotel_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HotelGalleryImages)
    query = query.filter(and_(models.HotelGalleryImages.id == id))
    hotel_gallery_images_edited_record = query.first()

    if hotel_gallery_images_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "hotel_id": hotel_id,
            "image_url": image_url,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hotel_gallery_images_edited_record, key, value)

        db.commit()

        db.refresh(hotel_gallery_images_edited_record)

        hotel_gallery_images_edited_record = (
            hotel_gallery_images_edited_record.to_dict()
            if hasattr(hotel_gallery_images_edited_record, "to_dict")
            else vars(hotel_gallery_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hotel_gallery_images_edited_record": hotel_gallery_images_edited_record
        },
    }
    return res


async def delete_hotel_gallery_images_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.HotelGalleryImages)
    query = query.filter(and_(models.HotelGalleryImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hotel_gallery_images_deleted = record_to_delete.to_dict()
    else:
        hotel_gallery_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hotel_gallery_images_deleted": hotel_gallery_images_deleted},
    }
    return res


async def get_user_badges_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    user_badges_one = query.first()

    user_badges_one = (
        (
            user_badges_one.to_dict()
            if hasattr(user_badges_one, "to_dict")
            else vars(user_badges_one)
        )
        if user_badges_one
        else user_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_one": user_badges_one},
    }
    return res


async def post_user_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBadges,
):
    id: Union[int, float] = raw_data.id
    badge_key: str = raw_data.badge_key
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    badge_icon_url: str = raw_data.badge_icon_url
    unlock_condition: str = raw_data.unlock_condition
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "badge_key": badge_key,
        "badge_name": badge_name,
        "created_at_dt": created_at_dt,
        "badge_icon_url": badge_icon_url,
        "unlock_condition": unlock_condition,
        "badge_description": badge_description,
    }
    new_user_badges = models.UserBadges(**record_to_be_added)
    db.add(new_user_badges)
    db.commit()
    db.refresh(new_user_badges)
    user_badges_inserted_record = new_user_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_inserted_record": user_badges_inserted_record},
    }
    return res


async def put_user_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBadgesId,
):
    id: Union[int, float] = raw_data.id
    badge_key: str = raw_data.badge_key
    badge_name: str = raw_data.badge_name
    badge_description: str = raw_data.badge_description
    badge_icon_url: str = raw_data.badge_icon_url
    unlock_condition: str = raw_data.unlock_condition
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))
    user_badges_edited_record = query.first()

    if user_badges_edited_record:
        for key, value in {
            "id": id,
            "badge_key": badge_key,
            "badge_name": badge_name,
            "created_at_dt": created_at_dt,
            "badge_icon_url": badge_icon_url,
            "unlock_condition": unlock_condition,
            "badge_description": badge_description,
        }.items():
            setattr(user_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_badges_edited_record)

        user_badges_edited_record = (
            user_badges_edited_record.to_dict()
            if hasattr(user_badges_edited_record, "to_dict")
            else vars(user_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_edited_record": user_badges_edited_record},
    }
    return res


async def delete_user_badges_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_badges_deleted = record_to_delete.to_dict()
    else:
        user_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_deleted": user_badges_deleted},
    }
    return res


async def get_experience_scenes(request: Request, db: Session):

    query = db.query(models.ExperienceScenes)

    experience_scenes_all = query.all()
    experience_scenes_all = (
        [new_data.to_dict() for new_data in experience_scenes_all]
        if experience_scenes_all
        else experience_scenes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experience_scenes_all": experience_scenes_all},
    }
    return res


async def get_experience_scenes_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.ExperienceScenes)
    query = query.filter(and_(models.ExperienceScenes.id == id))

    experience_scenes_one = query.first()

    experience_scenes_one = (
        (
            experience_scenes_one.to_dict()
            if hasattr(experience_scenes_one, "to_dict")
            else vars(experience_scenes_one)
        )
        if experience_scenes_one
        else experience_scenes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experience_scenes_one": experience_scenes_one},
    }
    return res


async def post_experience_scenes(
    request: Request,
    db: Session,
    raw_data: schemas.PostExperienceScenes,
):
    id: Union[int, float] = raw_data.id
    experience_id: Union[int, float] = raw_data.experience_id
    scene_order: Union[int, float] = raw_data.scene_order
    scene_title: str = raw_data.scene_title
    narrative_text: str = raw_data.narrative_text
    ghost_animation_key: str = raw_data.ghost_animation_key
    background_image_url: str = raw_data.background_image_url
    is_terminal: Union[int, float] = raw_data.is_terminal
    terminal_outcome: str = raw_data.terminal_outcome
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "is_terminal": is_terminal,
        "scene_order": scene_order,
        "scene_title": scene_title,
        "created_at_dt": created_at_dt,
        "experience_id": experience_id,
        "narrative_text": narrative_text,
        "terminal_outcome": terminal_outcome,
        "ghost_animation_key": ghost_animation_key,
        "background_image_url": background_image_url,
    }
    new_experience_scenes = models.ExperienceScenes(**record_to_be_added)
    db.add(new_experience_scenes)
    db.commit()
    db.refresh(new_experience_scenes)
    experience_scenes_inserted_record = new_experience_scenes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "experience_scenes_inserted_record": experience_scenes_inserted_record
        },
    }
    return res


async def put_experience_scenes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExperienceScenesId,
):
    id: Union[int, float] = raw_data.id
    experience_id: Union[int, float] = raw_data.experience_id
    scene_order: Union[int, float] = raw_data.scene_order
    scene_title: str = raw_data.scene_title
    narrative_text: str = raw_data.narrative_text
    ghost_animation_key: str = raw_data.ghost_animation_key
    background_image_url: str = raw_data.background_image_url
    is_terminal: Union[int, float] = raw_data.is_terminal
    terminal_outcome: str = raw_data.terminal_outcome
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ExperienceScenes)
    query = query.filter(and_(models.ExperienceScenes.id == id))
    experience_scenes_edited_record = query.first()

    if experience_scenes_edited_record:
        for key, value in {
            "id": id,
            "is_terminal": is_terminal,
            "scene_order": scene_order,
            "scene_title": scene_title,
            "created_at_dt": created_at_dt,
            "experience_id": experience_id,
            "narrative_text": narrative_text,
            "terminal_outcome": terminal_outcome,
            "ghost_animation_key": ghost_animation_key,
            "background_image_url": background_image_url,
        }.items():
            setattr(experience_scenes_edited_record, key, value)

        db.commit()

        db.refresh(experience_scenes_edited_record)

        experience_scenes_edited_record = (
            experience_scenes_edited_record.to_dict()
            if hasattr(experience_scenes_edited_record, "to_dict")
            else vars(experience_scenes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experience_scenes_edited_record": experience_scenes_edited_record},
    }
    return res


async def delete_experience_scenes_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.ExperienceScenes)
    query = query.filter(and_(models.ExperienceScenes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        experience_scenes_deleted = record_to_delete.to_dict()
    else:
        experience_scenes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experience_scenes_deleted": experience_scenes_deleted},
    }
    return res


async def get_story_upvotes(request: Request, db: Session):

    query = db.query(models.StoryUpvotes)

    story_upvotes_all = query.all()
    story_upvotes_all = (
        [new_data.to_dict() for new_data in story_upvotes_all]
        if story_upvotes_all
        else story_upvotes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_upvotes_all": story_upvotes_all},
    }
    return res


async def get_story_upvotes_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.StoryUpvotes)
    query = query.filter(and_(models.StoryUpvotes.id == id))

    story_upvotes_one = query.first()

    story_upvotes_one = (
        (
            story_upvotes_one.to_dict()
            if hasattr(story_upvotes_one, "to_dict")
            else vars(story_upvotes_one)
        )
        if story_upvotes_one
        else story_upvotes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_upvotes_one": story_upvotes_one},
    }
    return res


async def post_story_upvotes(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryUpvotes,
):
    id: Union[int, float] = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "story_id": story_id,
        "created_at_dt": created_at_dt,
    }
    new_story_upvotes = models.StoryUpvotes(**record_to_be_added)
    db.add(new_story_upvotes)
    db.commit()
    db.refresh(new_story_upvotes)
    story_upvotes_inserted_record = new_story_upvotes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_upvotes_inserted_record": story_upvotes_inserted_record},
    }
    return res


async def put_story_upvotes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryUpvotesId,
):
    id: Union[int, float] = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StoryUpvotes)
    query = query.filter(and_(models.StoryUpvotes.id == id))
    story_upvotes_edited_record = query.first()

    if story_upvotes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "story_id": story_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(story_upvotes_edited_record, key, value)

        db.commit()

        db.refresh(story_upvotes_edited_record)

        story_upvotes_edited_record = (
            story_upvotes_edited_record.to_dict()
            if hasattr(story_upvotes_edited_record, "to_dict")
            else vars(story_upvotes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_upvotes_edited_record": story_upvotes_edited_record},
    }
    return res


async def delete_story_upvotes_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.StoryUpvotes)
    query = query.filter(and_(models.StoryUpvotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_upvotes_deleted = record_to_delete.to_dict()
    else:
        story_upvotes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_upvotes_deleted": story_upvotes_deleted},
    }
    return res


async def get_story_comments(request: Request, db: Session):

    query = db.query(models.StoryComments)

    story_comments_all = query.all()
    story_comments_all = (
        [new_data.to_dict() for new_data in story_comments_all]
        if story_comments_all
        else story_comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_comments_all": story_comments_all},
    }
    return res


async def get_story_comments_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.StoryComments)
    query = query.filter(and_(models.StoryComments.id == id))

    story_comments_one = query.first()

    story_comments_one = (
        (
            story_comments_one.to_dict()
            if hasattr(story_comments_one, "to_dict")
            else vars(story_comments_one)
        )
        if story_comments_one
        else story_comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_comments_one": story_comments_one},
    }
    return res


async def post_story_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoryComments,
):
    id: Union[int, float] = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    comment_text: str = raw_data.comment_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "story_id": story_id,
        "comment_text": comment_text,
        "created_at_dt": created_at_dt,
    }
    new_story_comments = models.StoryComments(**record_to_be_added)
    db.add(new_story_comments)
    db.commit()
    db.refresh(new_story_comments)
    story_comments_inserted_record = new_story_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_comments_inserted_record": story_comments_inserted_record},
    }
    return res


async def put_story_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoryCommentsId,
):
    id: Union[int, float] = raw_data.id
    story_id: Union[int, float] = raw_data.story_id
    user_id: Union[int, float] = raw_data.user_id
    comment_text: str = raw_data.comment_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StoryComments)
    query = query.filter(and_(models.StoryComments.id == id))
    story_comments_edited_record = query.first()

    if story_comments_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "story_id": story_id,
            "comment_text": comment_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(story_comments_edited_record, key, value)

        db.commit()

        db.refresh(story_comments_edited_record)

        story_comments_edited_record = (
            story_comments_edited_record.to_dict()
            if hasattr(story_comments_edited_record, "to_dict")
            else vars(story_comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_comments_edited_record": story_comments_edited_record},
    }
    return res


async def delete_story_comments_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.StoryComments)
    query = query.filter(and_(models.StoryComments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        story_comments_deleted = record_to_delete.to_dict()
    else:
        story_comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"story_comments_deleted": story_comments_deleted},
    }
    return res


async def get_user_ghost_journal(request: Request, db: Session):

    query = db.query(models.UserGhostJournal)

    user_ghost_journal_all = query.all()
    user_ghost_journal_all = (
        [new_data.to_dict() for new_data in user_ghost_journal_all]
        if user_ghost_journal_all
        else user_ghost_journal_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_ghost_journal_all": user_ghost_journal_all},
    }
    return res


async def get_user_ghost_journal_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.UserGhostJournal)
    query = query.filter(and_(models.UserGhostJournal.id == id))

    user_ghost_journal_one = query.first()

    user_ghost_journal_one = (
        (
            user_ghost_journal_one.to_dict()
            if hasattr(user_ghost_journal_one, "to_dict")
            else vars(user_ghost_journal_one)
        )
        if user_ghost_journal_one
        else user_ghost_journal_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_ghost_journal_one": user_ghost_journal_one},
    }
    return res


async def post_user_ghost_journal(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserGhostJournal,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hotel_id: Union[int, float] = raw_data.hotel_id
    experience_session_id: Union[int, float] = raw_data.experience_session_id
    explored_at_dt: str = convert_to_datetime(raw_data.explored_at_dt)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "hotel_id": hotel_id,
        "explored_at_dt": explored_at_dt,
        "experience_session_id": experience_session_id,
    }
    new_user_ghost_journal = models.UserGhostJournal(**record_to_be_added)
    db.add(new_user_ghost_journal)
    db.commit()
    db.refresh(new_user_ghost_journal)
    user_ghost_journal_inserted_record = new_user_ghost_journal.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_ghost_journal_inserted_record": user_ghost_journal_inserted_record
        },
    }
    return res


async def put_user_ghost_journal_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserGhostJournalId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hotel_id: Union[int, float] = raw_data.hotel_id
    experience_session_id: Union[int, float] = raw_data.experience_session_id
    explored_at_dt: str = convert_to_datetime(raw_data.explored_at_dt)

    query = db.query(models.UserGhostJournal)
    query = query.filter(and_(models.UserGhostJournal.id == id))
    user_ghost_journal_edited_record = query.first()

    if user_ghost_journal_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "hotel_id": hotel_id,
            "explored_at_dt": explored_at_dt,
            "experience_session_id": experience_session_id,
        }.items():
            setattr(user_ghost_journal_edited_record, key, value)

        db.commit()

        db.refresh(user_ghost_journal_edited_record)

        user_ghost_journal_edited_record = (
            user_ghost_journal_edited_record.to_dict()
            if hasattr(user_ghost_journal_edited_record, "to_dict")
            else vars(user_ghost_journal_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_ghost_journal_edited_record": user_ghost_journal_edited_record},
    }
    return res


async def delete_user_ghost_journal_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.UserGhostJournal)
    query = query.filter(and_(models.UserGhostJournal.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_ghost_journal_deleted = record_to_delete.to_dict()
    else:
        user_ghost_journal_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_ghost_journal_deleted": user_ghost_journal_deleted},
    }
    return res


async def get_users(request: Request, db: Session):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "email": email,
        "password": password,
        "created_at": created_at,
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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at": created_at,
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


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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


async def get_user_earned_badges(request: Request, db: Session):

    query = db.query(models.UserEarnedBadges)

    user_earned_badges_all = query.all()
    user_earned_badges_all = (
        [new_data.to_dict() for new_data in user_earned_badges_all]
        if user_earned_badges_all
        else user_earned_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_earned_badges_all": user_earned_badges_all},
    }
    return res


async def get_user_earned_badges_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.UserEarnedBadges)
    query = query.filter(and_(models.UserEarnedBadges.id == id))

    user_earned_badges_one = query.first()

    user_earned_badges_one = (
        (
            user_earned_badges_one.to_dict()
            if hasattr(user_earned_badges_one, "to_dict")
            else vars(user_earned_badges_one)
        )
        if user_earned_badges_one
        else user_earned_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_earned_badges_one": user_earned_badges_one},
    }
    return res


async def post_user_earned_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserEarnedBadges,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "badge_id": badge_id,
        "earned_at_dt": earned_at_dt,
    }
    new_user_earned_badges = models.UserEarnedBadges(**record_to_be_added)
    db.add(new_user_earned_badges)
    db.commit()
    db.refresh(new_user_earned_badges)
    user_earned_badges_inserted_record = new_user_earned_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_earned_badges_inserted_record": user_earned_badges_inserted_record
        },
    }
    return res


async def put_user_earned_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserEarnedBadgesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.UserEarnedBadges)
    query = query.filter(and_(models.UserEarnedBadges.id == id))
    user_earned_badges_edited_record = query.first()

    if user_earned_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_id": badge_id,
            "earned_at_dt": earned_at_dt,
        }.items():
            setattr(user_earned_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_earned_badges_edited_record)

        user_earned_badges_edited_record = (
            user_earned_badges_edited_record.to_dict()
            if hasattr(user_earned_badges_edited_record, "to_dict")
            else vars(user_earned_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_earned_badges_edited_record": user_earned_badges_edited_record},
    }
    return res


async def delete_user_earned_badges_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.UserEarnedBadges)
    query = query.filter(and_(models.UserEarnedBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_earned_badges_deleted = record_to_delete.to_dict()
    else:
        user_earned_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_earned_badges_deleted": user_earned_badges_deleted},
    }
    return res


async def get_user_saved_hotels(request: Request, db: Session):

    query = db.query(models.UserSavedHotels)

    user_saved_hotels_all = query.all()
    user_saved_hotels_all = (
        [new_data.to_dict() for new_data in user_saved_hotels_all]
        if user_saved_hotels_all
        else user_saved_hotels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_saved_hotels_all": user_saved_hotels_all},
    }
    return res


async def get_user_saved_hotels_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.UserSavedHotels)
    query = query.filter(and_(models.UserSavedHotels.id == id))

    user_saved_hotels_one = query.first()

    user_saved_hotels_one = (
        (
            user_saved_hotels_one.to_dict()
            if hasattr(user_saved_hotels_one, "to_dict")
            else vars(user_saved_hotels_one)
        )
        if user_saved_hotels_one
        else user_saved_hotels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_saved_hotels_one": user_saved_hotels_one},
    }
    return res


async def post_user_saved_hotels(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSavedHotels,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hotel_id: Union[int, float] = raw_data.hotel_id
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "hotel_id": hotel_id,
        "saved_at_dt": saved_at_dt,
    }
    new_user_saved_hotels = models.UserSavedHotels(**record_to_be_added)
    db.add(new_user_saved_hotels)
    db.commit()
    db.refresh(new_user_saved_hotels)
    user_saved_hotels_inserted_record = new_user_saved_hotels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_saved_hotels_inserted_record": user_saved_hotels_inserted_record
        },
    }
    return res


async def put_user_saved_hotels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSavedHotelsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hotel_id: Union[int, float] = raw_data.hotel_id
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)

    query = db.query(models.UserSavedHotels)
    query = query.filter(and_(models.UserSavedHotels.id == id))
    user_saved_hotels_edited_record = query.first()

    if user_saved_hotels_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "hotel_id": hotel_id,
            "saved_at_dt": saved_at_dt,
        }.items():
            setattr(user_saved_hotels_edited_record, key, value)

        db.commit()

        db.refresh(user_saved_hotels_edited_record)

        user_saved_hotels_edited_record = (
            user_saved_hotels_edited_record.to_dict()
            if hasattr(user_saved_hotels_edited_record, "to_dict")
            else vars(user_saved_hotels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_saved_hotels_edited_record": user_saved_hotels_edited_record},
    }
    return res


async def delete_user_saved_hotels_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.UserSavedHotels)
    query = query.filter(and_(models.UserSavedHotels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_saved_hotels_deleted = record_to_delete.to_dict()
    else:
        user_saved_hotels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_saved_hotels_deleted": user_saved_hotels_deleted},
    }
    return res
