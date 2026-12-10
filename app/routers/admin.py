"""총무 관리자용 API: 승인, 반려, 지급 확인."""
from fastapi import APIRouter, Depends

from app import services
from app.auth import CurrentUser, require_admin
from app.database import get_db
from app.schemas import RequestOut

router = APIRouter()


@router.post("/{request_id}/approve", response_model=RequestOut)
def approve_request(
    request_id: int,
    user: CurrentUser = Depends(require_admin),
    conn=Depends(get_db),
):
    return services.approve_request(conn, request_id)


@router.post("/{request_id}/reject", response_model=RequestOut)
def reject_request(
    request_id: int,
    user: CurrentUser = Depends(require_admin),
    conn=Depends(get_db),
):
    return services.reject_request(conn, request_id)


@router.post("/{request_id}/pay", response_model=RequestOut)
def pay_request(
    request_id: int,
    user: CurrentUser = Depends(require_admin),
    conn=Depends(get_db),
):
    return services.pay_request(conn, request_id)
