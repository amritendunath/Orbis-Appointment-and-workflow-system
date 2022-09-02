from langchain_core.pydantic_v1 import constr, BaseModel, Field, validator
import re

class DateTimeModel(BaseModel):
    date: str = Field(..., description="Properly formatted date", pattern=r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$')

    @validator("date")
    def check_format_date(cls, v):
        if not re.match(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$', v):
            raise ValueError("The date should be in format 'YYYY-MM-DD HH:MM'")
        return v

class DateModel(BaseModel):
    date: str = Field(..., description="Properly formatted date", pattern=r'^\d{2}-\d{2}-\d{4}$')

    @validator("date")
    def check_format_date(cls, v):
        if not re.match(r'^\d{2}-\d{2}-\d{4}$', v):
            raise ValueError("The date must be in the format 'DD-MM-YYYY'")
        return v

class IdentificationNumberModel(BaseModel):
    id: int = Field(..., description="identification number without dots", pattern=r'^\d{7,8}$')

    @validator("id")
    def check_format_id(cls, v):
        if not re.match(r'^\d{7,8}$', str(v)):
            raise ValueError("The ID number should be a number of 7 or 8 digits")
        return v
