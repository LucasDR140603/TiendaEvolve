from pydantic import BaseModel,EmailStr,Field

class ErrorDetail(BaseModel):
    detail:str
    
class QuantityIn(BaseModel):
    quantity:int=Field(ge=1)