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


async def get_friendships(request: Request, db: Session):

    query = db.query(models.Friendships)

    friendships_all = query.all()
    friendships_all = (
        [new_data.to_dict() for new_data in friendships_all]
        if friendships_all
        else friendships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_all": friendships_all},
    }
    return res


async def get_friendships_requester_id(
    request: Request, db: Session, requester_id: Union[int, float]
):

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.requester_id == requester_id))

    friendships_one = query.first()

    friendships_one = (
        (
            friendships_one.to_dict()
            if hasattr(friendships_one, "to_dict")
            else vars(friendships_one)
        )
        if friendships_one
        else friendships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_one": friendships_one},
    }
    return res


async def post_friendships(
    request: Request,
    db: Session,
    raw_data: schemas.PostFriendships,
):
    requester_id: Union[int, float] = raw_data.requester_id
    addressee_id: Union[int, float] = raw_data.addressee_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "addressee_id": addressee_id,
        "requester_id": requester_id,
        "created_at_dt": created_at_dt,
    }
    new_friendships = models.Friendships(**record_to_be_added)
    db.add(new_friendships)
    db.commit()
    db.refresh(new_friendships)
    friendships_inserted_record = new_friendships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_inserted_record": friendships_inserted_record},
    }
    return res


async def put_friendships_requester_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFriendshipsRequesterId,
):
    requester_id: Union[int, float] = raw_data.requester_id
    addressee_id: Union[int, float] = raw_data.addressee_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.requester_id == requester_id))
    friendships_edited_record = query.first()

    if friendships_edited_record:
        for key, value in {
            "status": status,
            "addressee_id": addressee_id,
            "requester_id": requester_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(friendships_edited_record, key, value)

        db.commit()

        db.refresh(friendships_edited_record)

        friendships_edited_record = (
            friendships_edited_record.to_dict()
            if hasattr(friendships_edited_record, "to_dict")
            else vars(friendships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_edited_record": friendships_edited_record},
    }
    return res


async def delete_friendships_requester_id(
    request: Request, db: Session, requester_id: Union[int, float]
):

    query = db.query(models.Friendships)
    query = query.filter(and_(models.Friendships.requester_id == requester_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        friendships_deleted = record_to_delete.to_dict()
    else:
        friendships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"friendships_deleted": friendships_deleted},
    }
    return res


async def get_posts(request: Request, db: Session):

    query = db.query(models.Posts)

    posts_all = query.all()
    posts_all = (
        [new_data.to_dict() for new_data in posts_all] if posts_all else posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_all": posts_all},
    }
    return res


async def get_posts_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    posts_one = query.first()

    posts_one = (
        (posts_one.to_dict() if hasattr(posts_one, "to_dict") else vars(posts_one))
        if posts_one
        else posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_one": posts_one},
    }
    return res


async def post_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    photo_url: str = raw_data.photo_url
    caption: str = raw_data.caption
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "user_id": user_id,
        "photo_url": photo_url,
        "created_at_dt": created_at_dt,
    }
    new_posts = models.Posts(**record_to_be_added)
    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)
    posts_inserted_record = new_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_inserted_record": posts_inserted_record},
    }
    return res


async def put_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    photo_url: str = raw_data.photo_url
    caption: str = raw_data.caption
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))
    posts_edited_record = query.first()

    if posts_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "user_id": user_id,
            "photo_url": photo_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(posts_edited_record, key, value)

        db.commit()

        db.refresh(posts_edited_record)

        posts_edited_record = (
            posts_edited_record.to_dict()
            if hasattr(posts_edited_record, "to_dict")
            else vars(posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_edited_record": posts_edited_record},
    }
    return res


async def delete_posts_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        posts_deleted = record_to_delete.to_dict()
    else:
        posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_deleted": posts_deleted},
    }
    return res


async def get_comments(request: Request, db: Session):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_comments_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "post_id": post_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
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
    email: str = raw_data.email
    password: str = raw_data.password
    username: str = raw_data.username
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "username": username,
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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    username: str = raw_data.username
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "username": username,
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


async def get_stories(request: Request, db: Session):

    query = db.query(models.Stories)

    stories_all = query.all()
    stories_all = (
        [new_data.to_dict() for new_data in stories_all] if stories_all else stories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_all": stories_all},
    }
    return res


async def get_stories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    stories_one = query.first()

    stories_one = (
        (
            stories_one.to_dict()
            if hasattr(stories_one, "to_dict")
            else vars(stories_one)
        )
        if stories_one
        else stories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_one": stories_one},
    }
    return res


async def post_stories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStories,
):
    user_id: Union[int, float] = raw_data.user_id
    photo_url: str = raw_data.photo_url
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "photo_url": photo_url,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_stories = models.Stories(**record_to_be_added)
    db.add(new_stories)
    db.commit()
    db.refresh(new_stories)
    stories_inserted_record = new_stories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_inserted_record": stories_inserted_record},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: Union[int, float] = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "post_id": post_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def delete_comments_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
    }
    return res


async def put_stories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoriesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    photo_url: str = raw_data.photo_url
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))
    stories_edited_record = query.first()

    if stories_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "photo_url": photo_url,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(stories_edited_record, key, value)

        db.commit()

        db.refresh(stories_edited_record)

        stories_edited_record = (
            stories_edited_record.to_dict()
            if hasattr(stories_edited_record, "to_dict")
            else vars(stories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_edited_record": stories_edited_record},
    }
    return res


async def delete_stories_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stories_deleted = record_to_delete.to_dict()
    else:
        stories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_deleted": stories_deleted},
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


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrcml0aS50aXdhcmlAbm92b3N0YWNrLmNvbSIsICJ1c2VyX2lkIjogIjJhMGY1MzE2MTcyMzRhNGI4ZTQ3MGFmMzUyOWY5OWYzIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjJhMGY1MzE2MTcyMzRhNGI4ZTQ3MGFmMzUyOWY5OWYzIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc2MzE3MTM2LCAiZXhwaXJ5X3RpbWUiOiAxNzc2MzE3MTM2fQlCwhW14dtoJN3oL6qybvKA0VIyvEWhlVncaAnMFiZTEmREU2gRU3totCTrEIk03WJgZWjZiyY3e1NBb52rVgw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f329ae9aa1de4e22a3d7f25ce25d242a",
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

    secret_key = """HJcpowLz8ShVg-fPjx7FyHw1TQpL5JqWxeTrQKFvuDc="""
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


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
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

        record_to_be_added = {
            "email": user_identity,
            "password": encrypt_pass,
            "username": username,
        }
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

    secret_key = """HJcpowLz8ShVg-fPjx7FyHw1TQpL5JqWxeTrQKFvuDc="""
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


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """HJcpowLz8ShVg-fPjx7FyHw1TQpL5JqWxeTrQKFvuDc=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": user_profile},
    }
    return res
