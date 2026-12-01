import os
from typing import Optional
from fastapi import Depends, FastAPI, HTTPException, Path, Query
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from bd.database import Base, Session, engine
from models.movie import Movie as ModelMovie
from user_jwt import JWTBearer, createToken

app = FastAPI(
    title="Aprendiendo FastAPI",
    description="Una api en los primeros pasos",
    version="0.0.1",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

frontend_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), "frontend")
if os.path.isdir(frontend_dir):
    app.mount("/app", StaticFiles(directory=frontend_dir, html=True), name="frontend")


class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(default="Titulo de la pelicula", min_length=5, max_length=60)
    overview: str = Field(
        default="Descripcion de la pelicula", min_length=15, max_length=60
    )
    year: int = Field(default=2023)
    rating: float = Field(ge=1, le=10)
    category: str = Field(
        default="Aqui va la categoria", min_length=3, max_length=15
    )


class User(BaseModel):
    email: str
    password: str


@app.post("/login", tags=["authentication"])
def login(user: User):
    if user.email == "admin@correo.com" and user.password == "admin123":
        token: str = createToken(user.model_dump())
        return JSONResponse(content={"token": token}, status_code=200)
    raise HTTPException(status_code=401, detail="Credenciales inválidas")


@app.get("/", tags=["inicio"])
def read_root():
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    return HTMLResponse("<h2>Hola mundo!</h2>")


@app.get(
    "/movies",
    tags=["Movies"],
    dependencies=[Depends(JWTBearer())],
    status_code=200,
)
def get_movies():
    with Session() as db:
        data = db.query(ModelMovie).all()
        return JSONResponse(content=jsonable_encoder(data), status_code=200)


@app.get("/movies/{id}", tags=["Movies"], status_code=200)
def get_movie(id: int = Path(ge=0, le=100)):
    with Session() as db:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            return JSONResponse(
                status_code=404, content={"message": "Recurso no encontrado"}
            )
        return JSONResponse(content=jsonable_encoder(data), status_code=200)


@app.get("/movies/", tags=["Movies"], status_code=200)
def get_movies_by_category(
    category: str = Query(min_length=3, max_length=15)
):
    with Session() as db:
        data = (
            db.query(ModelMovie)
            .filter(ModelMovie.category.ilike(category))
            .all()
        )
        return JSONResponse(content=jsonable_encoder(data), status_code=200)


@app.post(
    "/movies",
    tags=["Movies"],
    dependencies=[Depends(JWTBearer())],
    status_code=201,
)
def create_movie(movie: Movie):
    with Session() as db:
        new_movie = ModelMovie(**movie.model_dump())
        db.add(new_movie)
        db.commit()
        db.refresh(new_movie)
        return JSONResponse(
            content={
                "message": "Se ha cargado una nueva pelicula",
                "movie": jsonable_encoder(new_movie),
            },
            status_code=201,
        )


@app.put(
    "/movies/{id}",
    tags=["Movies"],
    dependencies=[Depends(JWTBearer())],
    status_code=200,
)
def update_movie(id: int, movie: Movie):
    with Session() as db:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            raise HTTPException(status_code=404, detail="Pelicula no encontrada")
        data.title = movie.title
        data.overview = movie.overview
        data.year = movie.year
        data.rating = movie.rating
        data.category = movie.category
        db.commit()
        return JSONResponse(
            content={"message": "Se ha modificado la pelicula"},
            status_code=200,
        )


@app.delete(
    "/movies/{id}",
    tags=["Movies"],
    dependencies=[Depends(JWTBearer())],
    status_code=200,
)
def delete_movie(id: int):
    with Session() as db:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            raise HTTPException(status_code=404, detail="Pelicula no encontrada")
        db.delete(data)
        db.commit()
        return JSONResponse(
            content={"message": "Se ha eliminado una pelicula"},
            status_code=200,
        )