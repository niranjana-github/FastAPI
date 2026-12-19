from fastapi import FastAPI, Response, status, HTTPException,Depends
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional,List
from random import randrange
import psycopg2
from psycopg2.extras import RealDictCursor
import time
from sqlalchemy.orm import Session
from . import models,schemas,utils
from .database import engine ,get_db
from .routers import post,user,auth

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
    
while True:
    try:
        conn=psycopg2.connect(host='localhost',user='postgres',database='fastapi',password='Nirkat@123',cursor_factory=RealDictCursor)
        cursor=conn.cursor()
        print('connection success')
        break
    except Exception as error:
        print('database connection failed')
        print('ERROR :', error)
        time.sleep(2)
        
        
my_posts=[{"title":"title of post 1","content":"content of post 1","id":1},{"title":"fav foods", "content":"i love loaded fries","id":2}]

def find_post(id):
    for p in my_posts:
        if p['id']==id:
            return p
        
def find_index_post(id):
    for i,p in enumerate(my_posts):
        if p['id']==id:
            return i
        
app.include_router(post.router)      
app.include_router(user.router)  
app.include_router(auth.router)

@app.get("/")
def root():
    return {"message": "welcome to my api!!!"}

#@app.get("/sqlalchemy")
#   posts=db.query(models.Post).all()
 #   return{"data":posts}


    
