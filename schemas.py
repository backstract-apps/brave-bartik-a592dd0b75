from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminUsers(BaseModel):
    id: int
    user_id: int
    role: str
    granted_at_dt: Optional[str]=None


class ReadAdminUsers(BaseModel):
    id: int
    user_id: int
    role: str
    granted_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class ExperienceScenes(BaseModel):
    id: int
    experience_id: int
    scene_order: int
    scene_title: Optional[str]=None
    narrative_text: str
    ghost_animation_key: Optional[str]=None
    background_image_url: Optional[str]=None
    is_terminal: int
    terminal_outcome: Optional[str]=None
    created_at_dt: Optional[str]=None


class ReadExperienceScenes(BaseModel):
    id: int
    experience_id: int
    scene_order: int
    scene_title: Optional[str]=None
    narrative_text: str
    ghost_animation_key: Optional[str]=None
    background_image_url: Optional[str]=None
    is_terminal: int
    terminal_outcome: Optional[str]=None
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class GhostExperienceTemplates(BaseModel):
    id: int
    hotel_id: int
    title: str
    intro_text: str
    difficulty_level: str
    ambient_audio_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[str]=None


class ReadGhostExperienceTemplates(BaseModel):
    id: int
    hotel_id: int
    title: str
    intro_text: str
    difficulty_level: str
    ambient_audio_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class GhostExperiences(BaseModel):
    id: int
    hotel_id: int
    user_id: int
    experience_template_id: Optional[Union[int, float]]=None
    outcome: Optional[str]=None
    scenes_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None


class ReadGhostExperiences(BaseModel):
    id: int
    hotel_id: int
    user_id: int
    experience_template_id: Optional[Union[int, float]]=None
    outcome: Optional[str]=None
    scenes_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class GhostStories(BaseModel):
    id: int
    user_id: int
    hotel_id: int
    title: str
    content: str
    upvotes: int
    is_verified: int
    is_approved: int
    created_at_dt: Optional[str]=None


class ReadGhostStories(BaseModel):
    id: int
    user_id: int
    hotel_id: int
    title: str
    content: str
    upvotes: int
    is_verified: int
    is_approved: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class HauntedHotels(BaseModel):
    id: int
    name: str
    city: str
    state: str
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    haunting_score: int
    ghost_type: Optional[str]=None
    historical_lore: Optional[str]=None
    cover_image_url: Optional[str]=None
    ambient_audio_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[str]=None


class ReadHauntedHotels(BaseModel):
    id: int
    name: str
    city: str
    state: str
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    haunting_score: int
    ghost_type: Optional[str]=None
    historical_lore: Optional[str]=None
    cover_image_url: Optional[str]=None
    ambient_audio_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class HotelCategories(BaseModel):
    id: int
    category_name: str
    category_slug: str
    description: Optional[str]=None
    created_at_dt: Optional[str]=None


class ReadHotelCategories(BaseModel):
    id: int
    category_name: str
    category_slug: str
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class HotelCategoryMap(BaseModel):
    id: int
    hotel_id: int
    category_id: int


class ReadHotelCategoryMap(BaseModel):
    id: int
    hotel_id: int
    category_id: int
    class Config:
        from_attributes = True


class HotelGalleryImages(BaseModel):
    id: int
    hotel_id: int
    image_url: str
    caption: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None


class ReadHotelGalleryImages(BaseModel):
    id: int
    hotel_id: int
    image_url: str
    caption: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class HotelSightingReports(BaseModel):
    id: int
    hotel_id: int
    sighting_text: str
    reported_by: Optional[str]=None
    reported_date: Optional[str]=None
    created_at_dt: Optional[str]=None


class ReadHotelSightingReports(BaseModel):
    id: int
    hotel_id: int
    sighting_text: str
    reported_by: Optional[str]=None
    reported_date: Optional[str]=None
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    id: int
    user_id: int
    notification_type: str
    title: str
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[str]=None


class ReadNotifications(BaseModel):
    id: int
    user_id: int
    notification_type: str
    title: str
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class OtpVerifications(BaseModel):
    id: int
    user_id: int
    otp_code: str
    otp_purpose: str
    is_used: int
    expires_at_dt: str
    created_at_dt: Optional[str]=None


class ReadOtpVerifications(BaseModel):
    id: int
    user_id: int
    otp_code: str
    otp_purpose: str
    is_used: int
    expires_at_dt: str
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    id: int
    user_id: int
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None


class ReadProfiles(BaseModel):
    id: int
    user_id: int
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class SceneChoices(BaseModel):
    id: int
    scene_id: int
    choice_text: str
    next_scene_id: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None


class ReadSceneChoices(BaseModel):
    id: int
    scene_id: int
    choice_text: str
    next_scene_id: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class StoryComments(BaseModel):
    id: int
    story_id: int
    user_id: int
    comment_text: str
    created_at_dt: Optional[str]=None


class ReadStoryComments(BaseModel):
    id: int
    story_id: int
    user_id: int
    comment_text: str
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class StoryUpvotes(BaseModel):
    id: int
    story_id: int
    user_id: int
    created_at_dt: Optional[str]=None


class ReadStoryUpvotes(BaseModel):
    id: int
    story_id: int
    user_id: int
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class UserBadges(BaseModel):
    id: int
    badge_key: str
    badge_name: str
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    unlock_condition: Optional[str]=None
    created_at_dt: Optional[str]=None


class ReadUserBadges(BaseModel):
    id: int
    badge_key: str
    badge_name: str
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    unlock_condition: Optional[str]=None
    created_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class UserEarnedBadges(BaseModel):
    id: int
    user_id: int
    badge_id: int
    earned_at_dt: Optional[str]=None


class ReadUserEarnedBadges(BaseModel):
    id: int
    user_id: int
    badge_id: int
    earned_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class UserGhostJournal(BaseModel):
    id: int
    user_id: int
    hotel_id: int
    experience_session_id: Optional[Union[int, float]]=None
    explored_at_dt: Optional[str]=None


class ReadUserGhostJournal(BaseModel):
    id: int
    user_id: int
    hotel_id: int
    experience_session_id: Optional[Union[int, float]]=None
    explored_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class UserSavedHotels(BaseModel):
    id: int
    user_id: int
    hotel_id: int
    saved_at_dt: Optional[str]=None


class ReadUserSavedHotels(BaseModel):
    id: int
    user_id: int
    hotel_id: int
    saved_at_dt: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None


class ReadUsers(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None
    class Config:
        from_attributes = True




class PostHotelSightingReports(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    sighting_text: str = Field(..., max_length=100)
    reported_by: Optional[str]=None
    reported_date: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHotelSightingReportsId(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    sighting_text: str = Field(..., max_length=100)
    reported_by: Optional[str]=None
    reported_date: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSceneChoices(BaseModel):
    id: Union[int, float] = Field(...)
    scene_id: Union[int, float] = Field(...)
    choice_text: str = Field(..., max_length=300)
    next_scene_id: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutSceneChoicesId(BaseModel):
    id: Union[int, float] = Field(...)
    scene_id: Union[int, float] = Field(...)
    choice_text: str = Field(..., max_length=300)
    next_scene_id: Optional[Union[int, float]]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostOtpVerifications(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    otp_code: str = Field(..., max_length=10)
    otp_purpose: str = Field(..., max_length=30)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOtpVerificationsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    otp_code: str = Field(..., max_length=10)
    otp_purpose: str = Field(..., max_length=30)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHotelCategoryMap(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutHotelCategoryMapId(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostHotelCategories(BaseModel):
    id: Union[int, float] = Field(...)
    category_name: str = Field(..., max_length=100)
    category_slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHotelCategoriesId(BaseModel):
    id: Union[int, float] = Field(...)
    category_name: str = Field(..., max_length=100)
    category_slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGhostExperiences(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    experience_template_id: Optional[Union[int, float]]=None
    outcome: Optional[str]=None
    scenes_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGhostExperiencesId(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    experience_template_id: Optional[Union[int, float]]=None
    outcome: Optional[str]=None
    scenes_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGhostExperienceTemplates(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    intro_text: str = Field(..., max_length=100)
    difficulty_level: str = Field(..., max_length=20)
    ambient_audio_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGhostExperienceTemplatesId(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    intro_text: str = Field(..., max_length=100)
    difficulty_level: str = Field(..., max_length=20)
    ambient_audio_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHauntedHotels(BaseModel):
    id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=200)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    haunting_score: Union[int, float] = Field(...)
    ghost_type: Optional[str]=None
    historical_lore: Optional[str]=None
    cover_image_url: Optional[str]=None
    ambient_audio_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHauntedHotelsId(BaseModel):
    id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=200)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    haunting_score: Union[int, float] = Field(...)
    ghost_type: Optional[str]=None
    historical_lore: Optional[str]=None
    cover_image_url: Optional[str]=None
    ambient_audio_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGhostStories(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    content: str = Field(..., max_length=100)
    upvotes: Union[int, float] = Field(...)
    is_verified: Union[int, float] = Field(...)
    is_approved: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGhostStoriesId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    content: str = Field(..., max_length=100)
    upvotes: Union[int, float] = Field(...)
    is_verified: Union[int, float] = Field(...)
    is_approved: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminUsers(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=50)
    granted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=50)
    granted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=200)
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=200)
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHotelGalleryImages(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    caption: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHotelGalleryImagesId(BaseModel):
    id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    caption: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserBadges(BaseModel):
    id: Union[int, float] = Field(...)
    badge_key: str = Field(..., max_length=100)
    badge_name: str = Field(..., max_length=200)
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    unlock_condition: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBadgesId(BaseModel):
    id: Union[int, float] = Field(...)
    badge_key: str = Field(..., max_length=100)
    badge_name: str = Field(..., max_length=200)
    badge_description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    unlock_condition: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExperienceScenes(BaseModel):
    id: Union[int, float] = Field(...)
    experience_id: Union[int, float] = Field(...)
    scene_order: Union[int, float] = Field(...)
    scene_title: Optional[str]=None
    narrative_text: str = Field(..., max_length=100)
    ghost_animation_key: Optional[str]=None
    background_image_url: Optional[str]=None
    is_terminal: Union[int, float] = Field(...)
    terminal_outcome: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExperienceScenesId(BaseModel):
    id: Union[int, float] = Field(...)
    experience_id: Union[int, float] = Field(...)
    scene_order: Union[int, float] = Field(...)
    scene_title: Optional[str]=None
    narrative_text: str = Field(..., max_length=100)
    ghost_animation_key: Optional[str]=None
    background_image_url: Optional[str]=None
    is_terminal: Union[int, float] = Field(...)
    terminal_outcome: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryUpvotes(BaseModel):
    id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryUpvotesId(BaseModel):
    id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoryComments(BaseModel):
    id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    comment_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoryCommentsId(BaseModel):
    id: Union[int, float] = Field(...)
    story_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    comment_text: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserGhostJournal(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    experience_session_id: Optional[Union[int, float]]=None
    explored_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserGhostJournalId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    experience_session_id: Optional[Union[int, float]]=None
    explored_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserEarnedBadges(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserEarnedBadgesId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSavedHotels(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    saved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSavedHotelsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    hotel_id: Union[int, float] = Field(...)
    saved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetHotelSightingReportsIdQueryParams(BaseModel):
    """Query parameter validation for get_hotel_sighting_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHotelCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_hotel_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHotelCategoryMapIdQueryParams(BaseModel):
    """Query parameter validation for get_hotel_category_map_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHotelSightingReportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hotel_sighting_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSceneChoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_scene_choices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSceneChoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_scene_choices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHotelCategoryMapIdQueryParams(BaseModel):
    """Query parameter validation for delete_hotel_category_map_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHotelCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_hotel_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostExperiencesIdQueryParams(BaseModel):
    """Query parameter validation for get_ghost_experiences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostExperiencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghost_experiences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostExperienceTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for get_ghost_experience_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostExperienceTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghost_experience_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHauntedHotelsIdQueryParams(BaseModel):
    """Query parameter validation for get_haunted_hotels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHauntedHotelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_haunted_hotels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostStoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_ghost_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostStoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghost_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHotelGalleryImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_hotel_gallery_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHotelGalleryImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_hotel_gallery_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExperienceScenesIdQueryParams(BaseModel):
    """Query parameter validation for get_experience_scenes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExperienceScenesIdQueryParams(BaseModel):
    """Query parameter validation for delete_experience_scenes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryUpvotesIdQueryParams(BaseModel):
    """Query parameter validation for get_story_upvotes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryUpvotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_upvotes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoryCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_story_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoryCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_story_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserGhostJournalIdQueryParams(BaseModel):
    """Query parameter validation for get_user_ghost_journal_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserGhostJournalIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_ghost_journal_id"""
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


class GetUserEarnedBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_earned_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserEarnedBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_earned_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSavedHotelsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_saved_hotels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSavedHotelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_saved_hotels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
