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




class AdminUsers(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    role = Column(String)
    granted_at_dt = Column(String, nullable=True)


class ExperienceScenes(Base):
    __tablename__ = "experience_scenes"

    id = Column(Integer, primary_key=True)
    experience_id = Column(Integer)
    scene_order = Column(Integer)
    scene_title = Column(String, nullable=True)
    narrative_text = Column(String)
    ghost_animation_key = Column(String, nullable=True)
    background_image_url = Column(String, nullable=True)
    is_terminal = Column(Integer)
    terminal_outcome = Column(String, nullable=True)
    created_at_dt = Column(String, nullable=True)


class GhostExperienceTemplates(Base):
    __tablename__ = "ghost_experience_templates"

    id = Column(Integer, primary_key=True)
    hotel_id = Column(Integer)
    title = Column(String)
    intro_text = Column(String)
    difficulty_level = Column(String)
    ambient_audio_url = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(String, nullable=True)


class GhostExperiences(Base):
    __tablename__ = "ghost_experiences"

    id = Column(Integer, primary_key=True)
    hotel_id = Column(Integer)
    user_id = Column(Integer)
    experience_template_id = Column(Integer, nullable=True)
    outcome = Column(String, nullable=True)
    scenes_completed = Column(Integer, nullable=True)
    created_at_dt = Column(String, nullable=True)


class GhostStories(Base):
    __tablename__ = "ghost_stories"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    hotel_id = Column(Integer)
    title = Column(String)
    content = Column(String)
    upvotes = Column(Integer)
    is_verified = Column(Integer)
    is_approved = Column(Integer)
    created_at_dt = Column(String, nullable=True)


class HauntedHotels(Base):
    __tablename__ = "haunted_hotels"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    city = Column(String)
    state = Column(String)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    haunting_score = Column(Integer)
    ghost_type = Column(String, nullable=True)
    historical_lore = Column(String, nullable=True)
    cover_image_url = Column(String, nullable=True)
    ambient_audio_url = Column(String, nullable=True)
    is_featured = Column(Integer)
    created_at_dt = Column(String, nullable=True)


class HotelCategories(Base):
    __tablename__ = "hotel_categories"

    id = Column(Integer, primary_key=True)
    category_name = Column(String)
    category_slug = Column(String)
    description = Column(String, nullable=True)
    created_at_dt = Column(String, nullable=True)


class HotelCategoryMap(Base):
    __tablename__ = "hotel_category_map"

    id = Column(Integer, primary_key=True)
    hotel_id = Column(Integer)
    category_id = Column(Integer)


class HotelGalleryImages(Base):
    __tablename__ = "hotel_gallery_images"

    id = Column(Integer, primary_key=True)
    hotel_id = Column(Integer)
    image_url = Column(String)
    caption = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)
    created_at_dt = Column(String, nullable=True)


class HotelSightingReports(Base):
    __tablename__ = "hotel_sighting_reports"

    id = Column(Integer, primary_key=True)
    hotel_id = Column(Integer)
    sighting_text = Column(String)
    reported_by = Column(String, nullable=True)
    reported_date = Column(String, nullable=True)
    created_at_dt = Column(String, nullable=True)


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String, nullable=True)
    related_entity_type = Column(String, nullable=True)
    related_entity_id = Column(Integer, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(String, nullable=True)


class OtpVerifications(Base):
    __tablename__ = "otp_verifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    otp_code = Column(String)
    otp_purpose = Column(String)
    is_used = Column(Integer)
    expires_at_dt = Column(String)
    created_at_dt = Column(String, nullable=True)


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    created_at_dt = Column(String, nullable=True)


class SceneChoices(Base):
    __tablename__ = "scene_choices"

    id = Column(Integer, primary_key=True)
    scene_id = Column(Integer)
    choice_text = Column(String)
    next_scene_id = Column(Integer, nullable=True)
    sort_order = Column(Integer, nullable=True)


class StoryComments(Base):
    __tablename__ = "story_comments"

    id = Column(Integer, primary_key=True)
    story_id = Column(Integer)
    user_id = Column(Integer)
    comment_text = Column(String)
    created_at_dt = Column(String, nullable=True)


class StoryUpvotes(Base):
    __tablename__ = "story_upvotes"

    id = Column(Integer, primary_key=True)
    story_id = Column(Integer)
    user_id = Column(Integer)
    created_at_dt = Column(String, nullable=True)


class UserBadges(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True)
    badge_key = Column(String)
    badge_name = Column(String)
    badge_description = Column(String, nullable=True)
    badge_icon_url = Column(String, nullable=True)
    unlock_condition = Column(String, nullable=True)
    created_at_dt = Column(String, nullable=True)


class UserEarnedBadges(Base):
    __tablename__ = "user_earned_badges"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    badge_id = Column(Integer)
    earned_at_dt = Column(String, nullable=True)


class UserGhostJournal(Base):
    __tablename__ = "user_ghost_journal"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    hotel_id = Column(Integer)
    experience_session_id = Column(Integer, nullable=True)
    explored_at_dt = Column(String, nullable=True)


class UserSavedHotels(Base):
    __tablename__ = "user_saved_hotels"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    hotel_id = Column(Integer)
    saved_at_dt = Column(String, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String)
    password = Column(String)
    created_at = Column(String, nullable=True)


