from datetime import date

from pydantic import BaseModel, ConfigDict


class ForecastResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    date: date
    model_name: str
    predicted_price: float
    lower_bound: float
    upper_bound: float
