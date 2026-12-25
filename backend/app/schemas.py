from pydantic import BaseModel,EmailStr,Field

class ErrorDetail(BaseModel):
    detail:str
    
class QuantityIn(BaseModel):
    quantity:int=Field(ge=1)
    
class UserIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1)
    
class LoginIn(BaseModel):
    email: EmailStr
    password: str

class AddressIn(BaseModel):
    recipient_name: str = Field(min_length=1)
    street: str = Field(min_length=1)
    city: str = Field(min_length=1)
    postal_code: str = Field(min_length=1)
    country: str = Field(default="ES", min_length=2, max_length=2)