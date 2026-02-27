from pydantic import BaseModel
from typing import Optional


class LoginData(BaseModel):
    email: str
    password: str


class RegisterData(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: str
    phone: Optional[str] = None
    password: str


class Customer(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    phone: str
    address: str
    longitude: str
    latitude: str


class Product(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    buying_price: float
    selling_price: float
    weight: float
    quantity: int


class Order(BaseModel):
    id: Optional[int] = None
    customer_id: int
    user_id: Optional[int] = None
    installments: Optional[int] = None
    down_payment: Optional[float] = None
    total: Optional[float] = None
    status: Optional[str] = "pending"
    notes: Optional[str] = None


class OrderedItem(BaseModel):
    id: Optional[int] = None
    order_id: int
    product_id: int
    quantity: int
    unit_price: float
    total_price: float


class Payment(BaseModel):
    id: Optional[int] = None
    order_id: int
    amount: float
    payment_date: str
    payment_method: str
    notes: Optional[str] = None
