"""조회 API: 직원은 본인 신청만, 총무 관리자는 전체."""
from typing import List

from fastapi import APIRouter, Depends

from app import services
from app.auth import ROLE_ADMIN, CurrentUser, get_current_user
from app.database import get_db
from app.schemas import RequestOut

router = APIRouter()


@router.get("", response_model=List[RequestOut])
def list_requests(user: CurrentUser = Depends(get_current_user), conn=Depends(get_db)):
    return services.list_requests_for(conn, user.account_id, user.role == ROLE_ADMIN)


@router.get("/{request_id}", response_model=RequestOut)
def get_request(
    request_id: int,
    user: CurrentUser = Depends(get_current_user),
    conn=Depends(get_db),
):
    return services.get_request_for(conn, user.account_id, user.role == ROLE_ADMIN, request_id)
