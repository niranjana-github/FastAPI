from fastapi import FastAPI, Response, status, HTTPException
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional
from random import randrange
import psycopg2
from psycopg2.extras import RealDictCursor
import time

app = FastAPI()

class Post(BaseModel):
    title: str
    content: str
    published: bool=True
    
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

@app.get("/posts")
def get_posts():
    cursor.execute("""SELECT *FROM posts""")
    posts=cursor.fetchall()
    print(posts)
    return{"data": posts}

@app.post("/posts",status_code=status.HTTP_201_CREATED)
def create_post(post: Post):
    
   # print(post) #pedantic model
    #print(post.model_dump())  #dict 
    #post_dict=post.model_dump()
    #post_dict['id']= randrange(0,1000000)
    #my_posts.append(post_dict)
    cursor.execute("""insert into posts(title,content,published) values(%s,%s,%s) returning*""",(post.title,post.content,post.published))
    new_post=cursor.fetchone()
    conn.commit()
    return{"data": new_post}

#@app.get("/posts/latest")
#def get_latest_post():
 #   post=my_posts[len(my_posts)-1]
  #  return{"last post":post}

@app.get("/posts/{id}")
def get_post(id: int,response: Response):
    cursor.execute("""SELECT *FROM posts where id=%s""",(str(id),))
    post=cursor.fetchone()
    print(post)
    #post=find_post(id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} was not found')
        #response.status_code=status.HTTP_404_NOT_FOUND
        return{"message":f"post with id {id} not found"}
    return {"post_detail":post}

@app.delete("/posts/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id:int):
    cursor.execute("""DELETE FROM posts where id=%s returning *""",(str(id),))
    deleted_post=cursor.fetchone()
    conn.commit()
    if deleted_post==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} do not exist')
    
    
    #index=find_index_post(id)
    #if index==None:
     #   raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} do not exist')
    #my_posts.pop(index)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.put("/posts/{id}")
def update_post(id:int,post: Post):
    cursor.execute("""UPDATE posts set title=%s,content=%s,published=%s where id=%s returning *""",(post.title,post.content,post.published,str(id),))
    updated_post=cursor.fetchone()
    conn.commit()
    if updated_post==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} not found')
    return {"data":updated_post}
    
    #index=find_index_post(id)
    #if index==None:
    #    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f'post with id {id} not found')
    #post_dict=post.model_dump()
    #post_dict['id']=id
    #my_posts[index]=post_dict
    #return{"data":post_dict}