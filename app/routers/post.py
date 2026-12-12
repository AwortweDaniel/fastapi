from typing import Optional

from fastapi import FastAPI, Depends, status, HTTPException, APIRouter
from requests import Session

from sqlalchemy import func
from app import schemas
from app.database import get_db
from app import models, schemas, oauth2

router = APIRouter( prefix="/api/posts", tags=["Posts"])

@router.get("/", status_code=status.HTTP_200_OK, response_model=list[schemas.PostVoteCount])
async def get_posts(db: Session = Depends(get_db),limit: int = 10, skip: int = 0, search: Optional[str] = ""):
    posts = db.query(models.Post).all()

    results = (db.query(models.Post, func.count(models.Vote.post_id)
                .label("votes")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True)
                .group_by(models.Post.id)
                .filter(models.Post.title.contains(search))
                .limit(limit)
                .offset(skip)
                .all()
    )
    return results

# @app.post("/posts", status_code=status.HTTP_201_CREATED)
# async def create_post(post: Post, db: Session = Depends(get_db)):
#     post_dict = post.model_dump()
#     # cursor.execute("INSERT INTO posts (title, context, published) VALUES (%s, %s, %s) RETURNING id", 
#     #                (post_dict["title"], post_dict["context"], post_dict["published"]))
#     # post_id = cursor.fetchone()["id"]
#     # post_dict["id"] = post_id
#     # conn.commit()
#     return {"message": "Post created successfully", "post": post_dict}

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_post(post: schemas.CreatePost, db: Session = Depends(get_db), 
                      response_model=schemas.PostResponse, current_user: int = Depends(oauth2.get_current_user)):
    post_dict = post.model_dump()
    new_post = models.Post(owner_id=current_user.id, **post_dict)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


# @app.get("/posts/latest")
# async def get_latest_post():
#     cursor.execute("SELECT * FROM posts ORDER BY id DESC LIMIT 1")
#     latest_post = cursor.fetchone()
#     if latest_post:
#         return {"post": latest_post}
#     raise HTTPException(
#         status_code=status.HTTP_404_NOT_FOUND, detail="No posts found")

@router.get("/latest", status_code=status.HTTP_200_OK)
async def get_latest_post(db: Session = Depends(get_db), response_model=schemas.PostResponse):
    latest_post = db.query(models.Post).order_by(models.Post.id.desc()).first()
    if latest_post:
        return latest_post
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="No posts found"
        )

@router.get("/oldest", status_code=status.HTTP_200_OK)
async def get_oldest_post(db: Session = Depends(get_db), response_model=schemas.PostResponse):
    oldest_post = db.query(models.Post).order_by(models.Post.id.asc()).first()
    if oldest_post:
        return oldest_post
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="No posts found"
    )

# the {id} in the path indicates that this is a path parameter, 
# and FastAPI will automatically extract the value of the id from the URL and 
# pass it as an argument to the get_post function.

# @app.get("/posts/{id}")
# async def get_post(id: int):
#     cursor.execute("SELECT * FROM posts WHERE id = %s", (id,))
#     post = cursor.fetchone()
#     if post:
#         return {"post": post}
#     raise HTTPException(
#         status_code=status.HTTP_404_NOT_FOUND, 
#         detail="Post not found")  
# 
# 
@router.get("/{id}", status_code=status.HTTP_200_OK)
async def get_post(id: int, db: Session = Depends(get_db), response_model=schemas.PostResponse):
    post = (db.query(models.Post, func.count(models.Vote.post_id)
                .label("votes")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True)
                .group_by(models.Post.id)
                .filter(models.Post.id == id)
                .first())
    if post:
        return post
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Post not found"
    )


# @app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_post(id: int): 
#     cursor.execute("DELETE FROM posts WHERE id = %s", (id,))
#     if cursor.rowcount == 0:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Post not found"
#         )
#     conn.commit()
#     return {"message": "Post deleted successfully"}

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(id: int, db: Session = Depends(get_db), 
                      current_user: int = Depends(oauth2.get_current_user)):
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    if post.owner_id != current_user.id:   
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this post"
        )

    post_query.delete(synchronize_session=False)
    db.commit()
    return {"message": "Post deleted successfully"}



# @app.put("/posts/{id}")
# async def update_post(id: int, updated_post: Post):
#     cursor.execute("SELECT * FROM posts WHERE id = %s", (id,))
#     post = cursor.fetchone()
#     if not post:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Post not found"
#         )

#     updated_post_dict = updated_post.model_dump()
#     updated_post_dict["id"] = id

#     cursor.execute("UPDATE posts SET title = %s, context = %s, published = %s WHERE id = %s",
#                    (updated_post_dict["title"], updated_post_dict["context"], updated_post_dict["published"], id))
#     conn.commit()

#     return {"message": "Post updated successfully", "post": updated_post_dict}

@router.put("/{id}")
async def update_post(id: int, updated_post: schemas.UpdatePost, db: Session = Depends(get_db), 
                      response_model=schemas.PostResponse, current_user: int = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    if post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this post"
        )

    updated_post_dict = updated_post.model_dump()
    for key, value in updated_post_dict.items():
        setattr(post, key, value)

    db.commit()
    db.refresh(post)

    return post
