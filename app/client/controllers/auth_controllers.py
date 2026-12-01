from app.client.schemas.auth_schema import UserSignUpReqBody,UserSignUpResponse,LoginReqBody,LoginResponse
from app.database.database import getDB
from sqlalchemy.orm import Session
from fastapi import Depends,HTTPException, UploadFile
from app.client.models.auth_model import clientAuthModel
from app.core import security 
from fastapi.responses import JSONResponse
from pathlib import Path
import uuid
UPLOAD_DIR = Path("uploads/profile")

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def clientSignUp(
      user:UserSignUpReqBody,
      db: Session=Depends(getDB)
):
    existingEmail = db.query(clientAuthModel).filter(
        clientAuthModel.email == user.email
    ).first()

    username = security.generateUniqueUsername(user.name, db)

    if existingEmail:
        return JSONResponse(
        status_code=400,
        content={
            "statusCode": 400,
            "message": "this email already exist"
        }
        )


    newUser = clientAuthModel(
        name=user.name,
        username=username,
        email=user.email,
        phone=user.mobileNo,
        hashed_password=security.hashPassword(user.password),
        temp_token=security.generateRandomToken()
    )

    db.add(newUser)
    db.commit()
    db.refresh(newUser)

    return {
        "statusCode": 200,
        "message": "User is created!!",
        "response": newUser
    }


def login(
    user: LoginReqBody,
    db: Session = Depends(getDB)
):
    userExist = db.query(clientAuthModel).filter(
        clientAuthModel.email == user.email
    ).first()

    # 1. Check if user exists
    if not userExist:
        return JSONResponse(
            status_code=400,
            content={
                "statusCode": 400,
                "message": "Invalid email or Password"
            }
        )

    # 2. Verify password
    if not security.verifyPassword(
        user.password,
        userExist.hashed_password
    ):
        return JSONResponse(
            status_code=400,
            content={
                "statusCode": 400,
                "message": "Invalid email or Password"
            }
        )

    # 3. Check if customer is banned
    if userExist.is_banned:
        return JSONResponse(
            status_code=403,
            content={
                "statusCode": 403,
                "message": "Your account has been banned. Please contact support."
            }
        )

    # 4. Generate access token only if user is not banned
    accessToken = security.createAccessToken(data={
        "sub": str(userExist.id),
        "email": userExist.email
    })

    return {
        "statusCode": 200,
        "message": "Login successfully!",
        "response": userExist,
        "access_token": accessToken,
        "token_type": "bearer"
    }



def userVerifyEmail(
    email: str,
    db: Session
):
    user = db.query(clientAuthModel).filter(
        clientAuthModel.email == email.strip().lower()
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Email address is not registered"
        )

    if user.is_banned:
        raise HTTPException(
            status_code=403,
            detail="Your account has been banned"
        )

    return {
        "statusCode": 200,
        "message": "Email verified successfully",
        "response": {
            "email": user.email
        }
    }


# ==================================
# RESET USER PASSWORD
# ==================================

def userResetPassword(
    email: str,
    new_password: str,
    confirm_password: str,
    db: Session
):
    # Check password match
    if new_password != confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match"
        )

    # Find user
    user = db.query(clientAuthModel).filter(
        clientAuthModel.email == email.strip().lower()
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Email address is not registered"
        )

    if user.is_banned:
        raise HTTPException(
            status_code=403,
            detail="Your account has been banned"
        )

    try:
        # Hash new password
        user.hashed_password = security.hashPassword(
            new_password
        )

        db.commit()

        return {
            "statusCode": 200,
            "message": "Password changed successfully. Please login again."
        }

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to reset password"
        )
    

# ==================================
# GET USER PROFILE
# ==================================

def getUserProfile(
    current_user: clientAuthModel,
    db: Session
):
    user = db.query(clientAuthModel).filter(
        clientAuthModel.id == current_user.id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "statusCode": 200,
        "message": "Profile fetched successfully",
        "response": {
            "id": user.id,
            "name": user.name,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "profile_image": user.profile_image,
            "created_at": user.created_at,
            "updated_at": user.updated_at
        }
    }

# ==================================
# UPDATE USER PROFILE
# ==================================

def updateUserProfile(
    current_user: clientAuthModel,
    db: Session,
    name: str = None,
    username: str = None,
    phone: str = None,
    profile_image: UploadFile = None
):

    user = db.query(clientAuthModel).filter(
        clientAuthModel.id == current_user.id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    old_image = user.profile_image
    new_image_path = None

    try:

        # Update name
        if name is not None:
            user.name = name.strip()

        # Update username
        if username is not None:

            username = username.strip()

            existing_username = db.query(clientAuthModel).filter(
                clientAuthModel.username == username,
                clientAuthModel.id != user.id
            ).first()

            if existing_username:
                raise HTTPException(
                    status_code=400,
                    detail="Username already exists"
                )

            user.username = username

        # Update phone
        if phone is not None:

            phone = phone.strip()

            existing_phone = db.query(clientAuthModel).filter(
                clientAuthModel.phone == phone,
                clientAuthModel.id != user.id
            ).first()

            if existing_phone:
                raise HTTPException(
                    status_code=400,
                    detail="Phone number already exists"
                )

            user.phone = phone

        # Upload profile image
        if profile_image is not None:

            allowed_extensions = {
                ".jpg", ".jpeg", ".png", ".webp"
            }

            extension = Path(
                profile_image.filename or ""
            ).suffix.lower()

            allowed_types = {
                "image/jpeg",
                "image/png",
                "image/webp"
            }

            if extension not in allowed_extensions:
                raise HTTPException(
                    status_code=400,
                    detail="Only JPG, JPEG, PNG and WEBP images are allowed"
                )

            if profile_image.content_type not in allowed_types:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid image content type"
                )

            # Read image and check size (maximum 5 MB)
            image_data = profile_image.file.read()

            if len(image_data) == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded image is empty"
                )

            if len(image_data) > 5 * 1024 * 1024:
                raise HTTPException(
                    status_code=400,
                    detail="Image size must not exceed 5 MB"
                )

            # Generate unique filename
            file_name = f"{uuid.uuid4().hex}{extension}"

            file_path = UPLOAD_DIR / file_name

            with open(file_path, "wb") as file:
                file.write(image_data)

            new_image_path = f"uploads/profile/{file_name}"

            user.profile_image = new_image_path

        db.commit()
        db.refresh(user)

        # Delete previous image only after successful commit
        if new_image_path and old_image:
            old_path = Path(old_image)

            if old_path.is_file() and old_path.parent == UPLOAD_DIR:
                old_path.unlink(missing_ok=True)

        return {
    "statusCode": 200,
    "message": "Profile updated successfully",
    "response": {
        "id": user.id,
        "name": user.name,
        "username": user.username,
        "email": user.email,
        "phone": user.phone,
        "profile_image": user.profile_image,
        "created_at": user.created_at,
        "updated_at": user.updated_at
    }
}

    except HTTPException:
        db.rollback()

        if new_image_path:
            Path(new_image_path).unlink(missing_ok=True)

        raise

    except Exception:
        db.rollback()

        if new_image_path:
            Path(new_image_path).unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Unable to update profile"
        )
