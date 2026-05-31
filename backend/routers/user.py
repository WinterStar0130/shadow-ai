from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .. import crud
from ..database import get_db
from ..schemas import QuoteResponse
from .auth import get_current_user, security

router = APIRouter(prefix='/api', tags=['user'])


@router.get('/user/quota', response_model=QuoteResponse)
def quota(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    history = [
        {
            'action': record.action,
            'detail': record.detail,
            'created_at': record.created_at.isoformat(),
        }
        for record in current_user.history[-10:]
    ]
    return {'remaining_chars': current_user.remaining_chars, 'history': history}
