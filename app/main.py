import psycopg2

from fastapi import FastAPI 
from . import models

from .routers import post, user, auth, votes
from .database import engine, get_db


models.Base.metadata.create_all(bind=engine)

psycopg2.extras.register_default_json()


get_db()

app = FastAPI(title="Legit Posts", description="This is a sample FastAPI application.", version="1.0.0")


app.include_router(auth.router)
app.include_router(user.router)
app.include_router(post.router)
app.include_router(votes.router)



# the path operations has a decorator that defines the HTTP method and the path for the operation. 
# In this case, we are using the @app.get decorator to define a GET operation at the path "/". 
# The function root() is the operation function that will be called when a request is made to this path. 
# It returns a JSON response with a message indicating that "Legit is back!!!".

@app.get("/")
async def root():
    return {"message": "Legit post is back!!!"}


