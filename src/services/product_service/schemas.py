"""
Product API schemas.

Defines Pydantic models for validating product creation,
retrieval, and update requests and responses.
"""
from datetime import datetime
from pydantic import Field,BaseModel,ConfigDict

class ProductBase(BaseModel):
    """Define the common fields and validation rules for product data."""
    name : str = Field(min_length=1,max_length=100)
    category : str = Field(min_length=1,max_length=100)
    price : int = Field(gt=0)
    stock : int = Field(ge=0)


class ProductCreate(ProductBase):
    """Validate the data required to create a new product."""
    pass

class ProductResponse(ProductBase):
    """Define the product information returned by the API."""
    model_config = ConfigDict(from_attributes=True)

    product_id : int 
    stocked_date : datetime

class ProductUpdate(BaseModel):
    """Validate the optional fields allowed when updating a product."""
    name : str | None = Field(default=None, min_length=1, max_length=100,)
    category : str | None = Field(default=None, max_length=100)
    price : int | None = Field(default=None, gt=0)
    stock : int | None = Field(default=None, ge=0)
