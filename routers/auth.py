from fastapi import APIRouter, HTTPException, status, Response, Request, Depends
from models import LoginData, RegisterData
import auth_utils
import db

router = APIRouter(prefix="/api")


@router.post("/login")
def login(data: LoginData, response: Response):
    user = auth_utils.authenticate_user(data.email, data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = auth_utils.create_access_token({"sub": user["email"]})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,  # True in production
        samesite="lax",
        max_age=3600,
    )
    return {"token_type": "bearer"}


@router.post("/register", status_code=201)
def register(data: RegisterData):
    existing = db.get_user_by_email(data.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists")
    hashed = auth_utils.pwd_context.hash(data.password)
    user = db.create_user(data.first_name or "", data.last_name or "", data.email, data.phone or "", hashed, role="user")
    return {"registered": True, "email": user.get("email")}


@router.get("/me")
def read_me():
    return {"message": "This is a protected route!"}


@router.get("/check")
def check_logged_in(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return {"logged_in": False}
    try:
        payload = auth_utils.jwt.decode(token, auth_utils.SECRET_KEY, algorithms=[auth_utils.ALGORITHM])
        return {"logged_in": True, "email": payload.get("sub")}
    except auth_utils.jwt.ExpiredSignatureError:
        return {"logged_in": False, "reason": "token_expired"}
    except Exception:
        return {"logged_in": False, "reason": "invalid_token"}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token", path="/")
    return {"logged_out": True}
