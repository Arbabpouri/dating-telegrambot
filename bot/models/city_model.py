# region imports
from sqlalchemy.orm import Mapped, relationship, mapped_column
from sqlalchemy import ForeignKey
from typing import List
from settings.database import Base
# endregion

# region models

class ProvinceModel(Base):
    __tablename__ = "provinces"
    name: Mapped[str] = mapped_column(unique=True)
    citys: Mapped[List["CityModel"]] = relationship("CityModel", back_populates="province")
    
    

class CityModel(Base):
    __tablename__ = "citys"
    name: Mapped[str]
    province_id: Mapped[int] = mapped_column(ForeignKey("provinces.id"))
    province: Mapped["ProvinceModel"] = relationship("ProvinceModel", back_populates="citys")
    gps_x: Mapped[float] = mapped_column(default=0.0)
    gps_y: Mapped[float] = mapped_column(default=0.0)


# endregion
