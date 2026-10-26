import json
import os
from dotenv import load_dotenv
from sqlalchemy.orm import sessionmaker, DeclarativeBase, mapped_column, Mapped
from sqlalchemy import create_engine
from settings.config import DEFAULT_ADMINS_USER_ID
from functions.gps_functions import get_coordinates

load_dotenv()

# SQLALCHEMY_DATABASE_URL = "sqlite:///./database.db"
# SQLALCHEMY_DATABASE_URL = "postgresql+psycopg2://arbab:arbabpouri@127.0.0.1:5432/dating_bot_db"
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

SQLALCHEMY_DATABASE_URL = f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{DB_HOST}:{DB_PORT}/{POSTGRES_DB}"


# engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_size=60,
    max_overflow=360,
    pool_timeout=60,
    pool_recycle=1800,
)



SessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine, expire_on_commit=False
)


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)


from models import *


def default_data() -> None:

    with SessionLocal() as session:
        for admin in DEFAULT_ADMINS_USER_ID:
            user = session.query(UserModel).filter_by(user_id=admin).first()
            if not user:
                session.add(UserModel(user_id=admin, is_admin=True))

        configs = session.query(ConfigsModel).first()
        if not configs:
            configs = ConfigsModel()
            session.add(configs)

        with open(r"./settings/province_cities.json", "r", encoding="utf-8") as file:

            iran_provinces_cities = json.loads(file.read())

        for item in iran_provinces_cities:
            try:

                province = item.get("province", None)

                if not province:
                    continue

                get_province = (
                    session.query(ProvinceModel).filter_by(name=province).first()
                )

                if not get_province:
                    get_province = ProvinceModel(name=province)
                    session.add(get_province)
                    session.commit()
                    session.flush()

                cities = item.get("cities")

                for city in cities:

                    get_city = session.query(CityModel).filter_by(name=city).first()

                    if not get_city:

                        x, y = get_coordinates(city)

                        if not x and not y:
                            print("bad city : ", city, "in", province)
                            continue

                        session.add(
                            CityModel(
                                name=city, province_id=get_province.id, gps_x=x, gps_y=y
                            )
                        )

                    elif not get_city.gps_x and not get_city.gps_y:
                        print(get_city.name)
                        x, y = get_coordinates(city)
                        get_city.gps_x = x
                        get_city.gps_y = y

            except Exception as e:
                print(e)
                continue

        session.commit()
