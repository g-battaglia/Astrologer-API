"""
    This is part of Astrologer API (C) 2023 Giacomo Battaglia
"""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field
from pydantic_core import PydanticCustomError

now = datetime.now()


def legacy_integer(value):
    """Keep the Pydantic 1 numeric conversion used by the v3 request contract."""
    if isinstance(value, (str, float)):
        try:
            return int(value)
        except (OverflowError, ValueError):
            raise PydanticCustomError("int_parsing", "Input should be a valid integer") from None
    return value


def legacy_string(value):
    """Keep accepting numeric JSON values for fields such as the subject name."""
    if isinstance(value, (int, float)):
        return str(value)
    return value


LegacyInt = Annotated[int, BeforeValidator(legacy_integer)]
LegacyStr = Annotated[str, BeforeValidator(legacy_string)]


class SubjectModel(BaseModel):
    """Astrological type for a subject."""

    name: LegacyStr = Field(description="The name of the person to get the Birth Chart for.", example="Mario Rossi", type="string")
    year: LegacyInt = Field(description="The year of birth.", example=1946, type="integer")
    month: LegacyInt = Field(description="The month of birth.", example=6, type="integer")
    day: LegacyInt = Field(description="The day of birth.", example=16, type="integer")
    hour: LegacyInt = Field(description="The hour of birth.", example=10, type="integer")
    minute: LegacyInt = Field(description="The minute of birth.", example=10, type="integer")
    longitude: float = Field(default=0, description="The longitude of the birth location. Defaults on London.", example=12.4963655, type="number")
    latitude: float = Field(default=51.4825766, description="The latitude of the birth location. Defaults on London.", example=41.9027835, type="number")
    city: LegacyStr = Field(default="London", description="The name of city of birth.", example="Roma", type="string")
    timezone: LegacyStr = Field(default="Europe/London", description="The timezone of the birth location.", example="Europe/Rome", type="string")
    language: LegacyStr = Field(default="EN", description="The language of the birth chart, currently just English, Italian and Portuguese are available.", example="IT", type="string")


class TransitModel(BaseModel):
    """
    Astrological type for a transit.
    """

    year: LegacyInt = Field(default=now.year, description="The year of the transit.", type="integer")
    month: LegacyInt = Field(default=now.month, description="The month of the transit.", type="integer")
    day: LegacyInt = Field(default=now.day, description="The day of the transit.", type="integer")
    hour: LegacyInt = Field(default=now.hour, description="The hour of the transit.", type="integer")
    minute: LegacyInt = Field(default=now.minute, description="The minute of the transit.", type="integer")


class GeoCity(BaseModel):
    """
    Geo type for a city.
    """

    city: LegacyStr = Field(description="The name of the city.", example="Roma", type="string")
    country: LegacyStr = Field(description="2 letters initial of the country", example="IT", type="string")
