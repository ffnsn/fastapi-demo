from datetime import datetime

from fastapi import FastAPI,Query,HTTPException,Depends
from pydantic import BaseModel,Field
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from sqlalchemy import DateTime
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
from sqlalchemy.sql.functions import  func

app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}

#需求 分页，查询新闻 ->skip:跳过的记录数,limit: 10 http://127.0.0.1:8000/news/new_list123?skip=0&limit=10
@app.get("/news/new_list")
async def get_news_list(
        skip: int=Query(0,description="跳过的记录数",lt=100),
        limit: int=Query(100,description="返回的记录数"),):
    return {"skip": skip, "limit": limit}

@app.get("/books/book_list")
async def get_book_list(
        fenlei:str=Query("Python开发",description="图书分类",max_length=255,min_length=5),
        price:int=Query(0,description="图书价格",ge=50,le=100),):
    return {"fenlei":fenlei,"price":price}

#注册: 用户名和密码->str
class User(BaseModel):
    username: str = Field(default="张三",min_length=2,max_length=10)
    password: str = Field(...)

@app.post("/user/register")
async def create_user(user: User):
    return user

#08.请求体参数，设计新增图书，图书信息包含：书名、作者、出版社、售价
class Book(BaseModel):
    title: str =Field(...,min_length=2,max_length=20)
    author: str = Field(min_length=2,max_length=10)
    publish: str =Field("黑马出版社")
    price:float =Field(...,gt=0)

@app.post("/book/add")
async def create_book(book: Book):
    return book

# 装饰器中设置响应类
#接口  ：响应HTML代码
@app.get("/html",response_class=HTMLResponse)
async def get_html():
    return "<h1>一级标题</h1>"


#返回响应对象
#接口：返回一张图片内容
@app.get("/file")
async def get_file():
    path ="./files/头像.jpg"
    return FileResponse(path)

#需求: 新闻接口->响应数据格式 含id、title、content
class News(BaseModel):
    id:int
    title: str
    content: str

@app.get("/news/{id}",response_model=News)
async def get_news(id:int):
    return {
        "id":id,
        "title":f'这是第{id}本书',
       "content":"这是一本好书"
    }
#需求: 按id 查询新闻-》1-6
@app.get("/query_by_id_news/{id}")
async def get_news_plus(id:int):
    id_list=[1,2,3,4,5,6]
    if id not in id_list:
        raise HTTPException(status_code=404,detail="您查找的新闻不存在")
    return {"id":id}

#中间件
@app.middleware("http")
async def middleware1(request,call_next):
    print("中间件1 start")
    response = await call_next(request)
    print("中间件1 end")
    return response
#中间件
@app.middleware("http")
async def middleware2(request,call_next):
    print("中间件2 start")
    response = await call_next(request)
    print("中间件2 end")
    return response

#依赖注入
#分页参数逻辑共用 商品列表和用户列表

#1.依赖项（写共用函数）
async def commom_parameters(
        skip:int=Query(0,description="大于等于0",ge=0),
        limit:int=Query(10,description="小于等于0",le=60),
):
    return {"skip":skip,"limit":limit}
#2.from fastapi import Depends
#3.给需要的注入
@app.get("/good/good_list")
async def get_goods_list(commons=Depends(commom_parameters)):
    return commons

@app.get("/user/user_list")
async  def get_user_list(commons=Depends(commom_parameters)):
    return  commons

#1.创建异步引擎
ASYNC_DATABASE_URL ="mysql+aiomysql://root:123456@localhost:3306/fastapi_test/charset=utf8"
async_engine = create_async_engine(
    ASYNC_DATABASE_URL, #url
    echo=True ,     #可选，输出SQL日志
    pool_size = 10, #设置连接池 活跃的连接数
    max_overflow=20, #允许额外的连接数
)
#定义模型类: 基类+ 表对应的模型类
#基类: 创建时间、更新时间; 书籍表:id、书名、作者、价格、出版社
class  Base(DeclarativeBase):
    create_time: Mapped[datetime] =mapped_column(DateTime,insert_default=func.now(),default=func.now(),comment="创建时间")
    update_time:Mapped[datetime] =mapped_column(DateTime,insert_default=func.now(),onupdate=func.now(),default=func.now(), comment="修改时间")
class Book(Base):
    pass