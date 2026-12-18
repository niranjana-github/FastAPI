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

@app.get("/")
def root():
    return {"message": "welcome to my api!!!"}

#@app.get("/sqlalchemy")
#   posts=db.query(models.Post).all()
 #   return{"data":posts}

@app.get("/posts",response_model=List[schemas.Post])
def get_posts(db: Session= Depends(get_db)):
   posts=db.query(models.Post).all()
   # cursor.execute("""SELECT *FROM posts""")
    #posts=cursor.fetchall()
   print(posts)
   return posts

@app.post("/posts",status_code=status.HTTP_201_CREATED,response_model=schemas.Post)
def create_post(post: schemas.PostCreate,db:Session=Depends(get_db)):
    
   # print(post) #pedantic model
    #print(post.model_dump())  #dict 
    #post_dict=post.model_dump()
    #post_dict['id']= randrange(0,1000000)
    #my_posts.append(post_dict)
    
    #cursor.execute("""insert into posts(title,content,published) values(%s,%s,%s) returning*""",(post.title,post.content,post.published))
    #new_post=cursor.fetchone()
    #conn.commit()
    
    new_post=models.Post(**post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

#@app.get("/posts/latest")
#def get_latest_post():
 #   post=my_posts[len(my_posts)-1]
  #  return{"last post":post}

@app.get("/posts/{id}",response_model=schemas.Post)
#def get_post(id: int,response: Response):
    #cursor.execute("""SELECT *FROM posts where id=%s""",(str(id),))
    #post=cursor.fetchone()
    #print(post)
    #post=find_post(id)
def get_post(id:int,db:Session=Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} was not found')
        #response.status_code=status.HTTP_404_NOT_FOUND
        return{"message":f"post with id {id} not found"}
    return post

@app.delete("/posts/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id:int,db:Session=Depends(get_db)):
    #cursor.execute("""DELETE FROM posts where id=%s returning *""",(str(id),))
    #deleted_post=cursor.fetchone()
    #conn.commit()
    
    post=db.query(models.Post).filter(models.Post.id==id)
    #if deleted_post==None:
    if post.first()==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} do not exist')
    post.delete(synchronize_session=False)
    db.commit()
    
    #index=find_index_post(id)
    #if index==None:
     #   raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} do not exist')
    #my_posts.pop(index)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.put("/posts/{id}",response_model=schemas.Post)
def update_post(id:int,updated_post: schemas.PostCreate,db:Session=Depends(get_db)):
    #cursor.execute("""UPDATE posts set title=%s,content=%s,published=%s where id=%s returning *""",(post.title,post.content,post.published,str(id),))
    #updated_post=cursor.fetchone()
    #conn.commit()
    
    post_query=db.query(models.Post).filter(models.Post.id==id)
    post =post_query.first()
    #if updated_post==None:
    if post==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} not found')
    post_query.update(updated_post.model_dump(),synchronize_session=False)
    db.commit()
    return post_query.first()

    #index=find_index_post(id)
    #if index==None:
    #    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} not found')
    #post_dict=post.model_dump()
    #post_dict['id']=id
    #my_posts[index]=post_dict
    #return{"data":post_dict}
    
@app.post("/users",status_code=status.HTTP_201_CREATED,response_model=schemas.UserOut)
def create_user(user:schemas.UserCreate,db:Session=Depends(get_db)):
    hashed_password=utils.hash(user.password)
    user.password=hashed_password
    new_user=models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

