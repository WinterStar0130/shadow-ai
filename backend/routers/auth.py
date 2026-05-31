from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from .. import crud
from ..database import get_db
from ..schemas import LoginRequest, LoginResponse

router = APIRouter(prefix='/api', tags=['auth'])
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    token = credentials.credentials
    user = crud.get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=401, detail='无效的令牌。')
    return user


@router.post('/login', response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    if request.login_type == 'email' and request.email:
        user = crud.get_user_by_email(db, request.email)
        if not user:
            user = crud.create_user(db, email=request.email)
        return {'token': user.token, 'user_id': user.id}

    if request.login_type == 'phone' and request.phone:
        user = crud.get_user_by_phone(db, request.phone)
        if not user:
            user = crud.create_user(db, phone=request.phone)
        return {'token': user.token, 'user_id': user.id}

    if request.login_type == 'wechat':
        raise HTTPException(status_code=501, detail='微信登录接口预留，当前暂不支持。')

    raise HTTPException(status_code=400, detail='登录参数不完整。')
