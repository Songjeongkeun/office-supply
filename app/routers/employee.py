"""직원용 API: 등록, 수정, 취소. 요청자는 토큰에서만 설정한다."""
from fastapi import APIRouter, Depends

from app import services
from app.auth import CurrentUser, require_employee
from app.database import get_db
from app.schemas import RequestIn, RequestOut

router = APIRouter()


@router.post("", response_model=RequestOut, status_code=201)
def create_request(
    payload: RequestIn,
    user: CurrentUser = Depends(require_employee),
    conn=Depends(get_db),
):
    return services.create_request(conn, user.account_id, payload.item_name, payload.quantity)


@router.patch("/{request_id}", response_model=RequestOut)
def update_request(
    request_id: int,
    payload: RequestIn,
    user: CurrentUser = Depends(require_employee),
    conn=Depends(get_db),
):
    return services.update_request(
        conn, user.account_id, request_id, payload.item_name, payload.quantity
    )


@router.post("/{request_id}/cancel", response_model=RequestOut)
def cancel_request(
    request_id: int,
    user: CurrentUser = Depends(require_employee),
    conn=Depends(get_db),
):
    return services.cancel_request(conn, user.account_id, request_id)
