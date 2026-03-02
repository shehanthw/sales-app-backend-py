from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# app
app = FastAPI()

# Allow CORS for frontend
origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://localhost:5173",  # Vite default
    "http://46.225.118.152",
    "http://46.225.118.152:80",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include routers
from routers import auth as auth_router
from routers import customers as customers_router
from routers import products as products_router
from routers import orders as orders_router

app.include_router(auth_router.router)
app.include_router(customers_router.router)
app.include_router(products_router.router)
app.include_router(orders_router.router)
