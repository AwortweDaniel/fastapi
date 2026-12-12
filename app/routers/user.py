from typing import List
from fastapi import FastAPI, Depends, status, HTTPException, APIRouter

from app.database import get_db
from app import models, schemas, utils, oauth2
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal, get_db



router = APIRouter( prefix="/api/users", tags=["Users"])

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.UserResponse)
async def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    user_dict = user.model_dump()
    user_dict["password"] = utils.hash_password(user_dict["password"])
    new_user = models.User(**user_dict)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.get("/{id}", status_code=status.HTTP_200_OK, response_model=schemas.UserResponse)
async def get_user(id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.get("/", status_code=status.HTTP_200_OK, response_model=List[schemas.UserResponse])
async def get_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users

@router.get("/email/{email}", status_code=status.HTTP_200_OK)
async def get_user_by_email(email: str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(id: int, db: Session = Depends(get_db), 
                      current_user: int = Depends(oauth2.get_current_user)):
    user = db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if user.id != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this user"
        )
    db.delete(user)
    db.commit()
    return {"message": "User deleted successfully"}

@router.put("/{id}", status_code=status.HTTP_200_OK)
async def update_user(id: int, updated_user: schemas.UserCreate, 
                      db: Session =  Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    user = db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if user.id != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )

    updated_user_dict = updated_user.model_dump()
    updated_user_dict["password"] = utils.hash_password(updated_user_dict["password"])
    for key, value in updated_user_dict.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return user