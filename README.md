# 사내 사무용품 신청 관리

## 프로젝트 개요
직원이 사무용품(품목명, 수량)을 신청하고, 총무 관리자가 승인·반려·지급 확인을 처리하며, 모든 사용자가 신청 상태를 직접 조회하는 사내 업무용 웹서비스입니다(PC 웹). 상태 확인 문의를 줄이는 것이 목표입니다.

상태: 신청 대기 → 취소 완료 / 승인 완료 / 반려 완료, 승인 완료 → 지급 완료. 취소·반려·지급 완료는 변경할 수 없습니다.

## 구현한 기능
- FEAT-001 신청 등록
- FEAT-002 신청 수정
- FEAT-003 신청 취소
- FEAT-004 신청 승인
- FEAT-005 신청 반려
- FEAT-006 지급 확인
- FEAT-007 신청 조회

## 기술 스택
- 프론트엔드: React (Vite)
- 백엔드: FastAPI
- 데이터베이스: SQLite (실행 계약에 따라 기획서의 PostgreSQL 대신 사용)
- 인증·인가: OIDC JWT 액세스 토큰 검증(Authlib), FastAPI Security/Depends 기반 RBAC
- 외부 연동: HTTPX (선택 사항: OIDC_JWKS_URI 설정 시 공개키 조회)

## 폴더 구조
```
app/                FastAPI 서버 (auth, config, database, repository, services, routers, main)
frontend/           React 화면 (src/screens: 목록, 등록, 상세)
tests/              pytest 테스트
Dockerfile          화면 빌드 + 서버 다단계 빌드
requirements.txt    Python 패키지
```

## 설치·실행
Docker:
```bash
docker build -t office-supply --build-arg GIT_SHA=local .
docker run --rm -p 8000:8000 office-supply
```

로컬(화면 빌드 후 서버 실행):
```bash
pip install -r requirements.txt
cd frontend && npm install && npm run build && cd ..
mkdir -p static && cp -r frontend/dist/. static/
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

접속 주소: http://localhost:8000 (상태 확인: `/health`, 버전: `/version`)

화면은 액세스 토큰이 필요합니다. 사내 로그인 후 `http://localhost:8000/#access_token=<토큰>` 형태로 전달하거나 브라우저 sessionStorage의 `access_token`에 저장합니다.

## 테스트
```bash
python -m pytest
```

## 환경변수
| 이름 | 설명 |
|------|------|
| DB_PATH | SQLite 파일 경로 |
| STATIC_DIR | 빌드된 화면 디렉터리 |
| GIT_SHA | `/version`이 돌려주는 커밋 해시 |
| PORT | 시작 시 출력하는 접속 주소의 포트(서버 포트는 uvicorn 옵션) |
| OIDC_ISSUER | 토큰 발급자(iss) |
| OIDC_AUDIENCE | 토큰 대상(aud) |
| OIDC_JWT_KEY | 토큰 서명 검증 키(HS256 비밀 값 또는 PEM 공개키) |
| OIDC_ALGORITHMS | 허용 서명 알고리즘(쉼표 구분) |
| OIDC_JWKS_URI | JWKS 주소(설정 시 HTTPX로 공개키 조회) |
| OIDC_ACCOUNT_CLAIM | 계정 ID 클레임 이름 |
| OIDC_ROLE_CLAIM | 역할 클레임 이름 |
| OIDC_EMPLOYEE_ROLES | 직원 역할 값(쉼표 구분) |
| OIDC_ADMIN_ROLES | 총무 관리자 역할 값(쉼표 구분) |
