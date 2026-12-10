```json
{
  "overview": {
    "project_name": "사내 사무용품 신청 관리",
    "team_name": "총무팀",
    "team_members": [
      "기획 담당자",
      "개발 담당자"
    ],
    "written_on": "2026-12-10",
    "summary": "직원의 사무용품 신청과 관리자의 지급 처리를 관리한다."
  },
  "user_problem": {
    "target_users": "직원, 총무 관리자",
    "usage_context": "직원이 사무용품을 신청하고 지급 상태를 확인할 때 사용한다.",
    "current_method": "메일로 신청하고 관리자가 별도 표로 관리한다.",
    "pain_points": "신청 상태 확인이 어렵다.",
    "evidence": [
      "테스트용 가정으로 최근 4주간 상태 확인 문의가 30건 발생했다."
    ]
  },
  "goals": {
    "expected_change": "직원이 신청 상태를 직접 확인한다.",
    "metrics": [
      {
        "name": "상태 확인 문의 건수",
        "current_value": "최근 4주 30건",
        "target_value": "출시 후 첫 4주 10건 이하",
        "measurement_method": "총무 관리자가 문의 건수를 집계한다.",
        "measurement_timing": "출시 4주 후"
      }
    ]
  },
  "release_scope": {
    "features": [
      {
        "id": "FEAT-001",
        "name": "신청 등록",
        "behavior_and_value": "직원이 품목명과 수량을 입력하여 신청한다. 품목명은 앞뒤 공백 제거 후 1~100자이며 수량은 1~100 사이 정수다.",
        "priority": "P0",
        "included_in_release": true,
        "done_criteria": [
          "품목명과 수량이 유효하면 신청 대기 상태로 저장한다.",
          "저장 후 신청 상세 화면을 표시한다."
        ]
      },
      {
        "id": "FEAT-002",
        "name": "신청 수정",
        "behavior_and_value": "직원이 본인의 신청 대기 내역을 수정한다. 수정할 수 있는 값은 품목명과 수량이다. 품목명은 앞뒤 공백 제거 후 1~100자이며 수량은 1~100 사이 정수다.",
        "priority": "P0",
        "included_in_release": true,
        "done_criteria": [
          "본인의 신청 대기 내역에서 품목명과 수량을 수정할 수 있다.",
          "수정 후 신청 대기 상태를 유지한다."
        ]
      },
      {
        "id": "FEAT-003",
        "name": "신청 취소",
        "behavior_and_value": "직원이 본인의 신청 대기 내역을 취소한다.",
        "priority": "P0",
        "included_in_release": true,
        "done_criteria": [
          "본인의 신청 대기 내역만 취소할 수 있다.",
          "취소 시 취소 완료 상태로 변경한다."
        ]
      },
      {
        "id": "FEAT-004",
        "name": "신청 승인",
        "behavior_and_value": "총무 관리자가 신청 대기 내역을 승인한다.",
        "priority": "P0",
        "included_in_release": true,
        "done_criteria": [
          "총무 관리자만 신청 대기 내역을 승인할 수 있다.",
          "승인 시 승인 완료 상태로 변경한다."
        ]
      },
      {
        "id": "FEAT-005",
        "name": "신청 반려",
        "behavior_and_value": "총무 관리자가 신청 대기 내역을 반려한다.",
        "priority": "P0",
        "included_in_release": true,
        "done_criteria": [
          "총무 관리자만 신청 대기 내역을 반려할 수 있다.",
          "반려 시 반려 완료 상태로 변경한다."
        ]
      },
      {
        "id": "FEAT-006",
        "name": "지급 확인",
        "behavior_and_value": "총무 관리자가 승인 완료 내역의 지급을 확인한다.",
        "priority": "P0",
        "included_in_release": true,
        "done_criteria": [
          "총무 관리자만 승인 완료 내역을 지급 처리할 수 있다.",
          "지급 처리 시 지급 완료 상태로 변경한다."
        ]
      },
      {
        "id": "FEAT-007",
        "name": "신청 조회",
        "behavior_and_value": "직원과 총무 관리자가 권한에 따라 신청 내역을 조회한다. 직원은 본인 신청만 조회하고 총무 관리자는 전체 신청을 조회한다. 목록과 상세 화면에서 품목명, 수량, 신청 상태를 표시한다.",
        "priority": "P0",
        "included_in_release": true,
        "done_criteria": [
          "직원은 본인 신청만 조회하고 총무 관리자는 전체 신청을 조회한다.",
          "목록과 상세 화면에서 품목명, 수량, 신청 상태를 표시한다."
        ]
      }
    ],
    "out_of_scope": [
      "재고 관리",
      "결제",
      "자동 알림"
    ],
    "supported_platforms": [
      "PC 웹"
    ],
    "project_type": "사내 업무용 웹서비스",
    "tech_stack": [
      {
        "area": "프론트엔드",
        "choice": "React",
        "reason": "신청 입력과 조회 화면을 구현한다.",
        "origin": "explicit"
      },
      {
        "area": "백엔드",
        "choice": "FastAPI",
        "reason": "신청 및 상태 변경 API를 구현한다.",
        "origin": "explicit"
      },
      {
        "area": "데이터베이스",
        "choice": "PostgreSQL",
        "reason": "신청 정보와 상태를 저장한다.",
        "origin": "explicit"
      },
      {
        "area": "인증·인가",
        "choice": "사내 OpenID Connect (OIDC), Authlib, FastAPI Security, Depends, RBAC",
        "reason": "사내 계정 인증과 서버 측 역할 및 소유권 검증에 사용한다.",
        "origin": "explicit"
      },
      {
        "area": "외부 연동",
        "choice": "HTTPS, HTTPX",
        "reason": "사내 OIDC 제공자와 안전하게 연동한다.",
        "origin": "explicit"
      }
    ],
    "service_components_and_integrations": "React, FastAPI, PostgreSQL, 사내 OIDC 제공자로 구성한다. 사내 OIDC 제공자는 JWT 액세스 토큰과 직원 및 총무 관리자 역할을 제공한다고 가정한다. 다른 외부 연동은 없다.",
    "access_install_and_run": "사내망에서 PC 브라우저로 HTTPS 접속 후 사내 계정으로 로그인한다."
  },
  "user_experience": {
    "flow": "직원이 신청하고 필요하면 수정하거나 취소한다. 총무 관리자가 승인 또는 반려하고 승인한 신청을 지급 처리한다. 사용자는 신청 상태를 조회한다.",
    "screens": [
      {
        "id": null,
        "screen_or_step": "신청 목록 화면",
        "displayed_information": "품목명, 수량, 신청 상태",
        "input_fields": [],
        "user_action": "신청을 선택하거나 신규 신청을 등록한다.",
        "next_screen": "신청 상세 화면 또는 신청 등록 화면",
        "related_features": [
          "FEAT-007",
          "FEAT-001"
        ]
      },
      {
        "id": null,
        "screen_or_step": "신청 등록 화면",
        "displayed_information": "품목명과 수량 입력란",
        "input_fields": [
          "품목명",
          "수량"
        ],
        "user_action": "직원이 값을 입력하고 등록한다.",
        "next_screen": "신청 상세 화면",
        "related_features": [
          "FEAT-001"
        ]
      },
      {
        "id": null,
        "screen_or_step": "신청 상세 화면",
        "displayed_information": "품목명, 수량, 신청 상태",
        "input_fields": [
          "품목명",
          "수량(수정 시)"
        ],
        "user_action": "역할과 상태에 따라 수정, 취소, 승인, 반려, 지급 확인을 수행한다.",
        "next_screen": "신청 상세 화면",
        "related_features": [
          "FEAT-007",
          "FEAT-002",
          "FEAT-003",
          "FEAT-004",
          "FEAT-005",
          "FEAT-006"
        ]
      }
    ],
    "design_links": []
  },
  "policies": {
    "eligibility_and_permissions": "사내 계정 로그인이 필수다. 서버에서 액세스 토큰의 서명, 발급자, 대상, 만료 시각과 역할을 검증한다. 직원은 본인 신청의 등록, 수정, 취소, 조회만 가능하다. 총무 관리자는 전체 조회, 승인, 반려, 지급 확인만 가능하다. 사내 OIDC 제공자는 JWT 액세스 토큰과 직원 및 총무 관리자 역할을 제공한다고 가정한다.",
    "behavior_and_state_changes": "신청 대기는 직원이 신청을 등록하고 관리자가 아직 승인하거나 반려하지 않은 상태다. 신청 대기에서 취소 완료, 승인 완료, 반려 완료로 변경할 수 있으며 승인 완료에서 지급 완료로 변경할 수 있다. 취소 완료, 반려 완료, 지급 완료는 변경할 수 없다.\n필수 입력값이 누락되거나 유효하지 않으면 저장하지 않는다. 이 경우 사용자에게 “품목명과 수량을 확인해 주세요.”라고 안내하며, 입력값을 수정하여 다시 제출하도록 한다. 저장 실패 시 트랜잭션을 롤백하고 기존 데이터를 유지한다.\n현재 상태에서 허용되지 않는 변경을 요청하면 기존 상태를 유지하고, 사용자에게 “현재 상태에서는 처리할 수 없습니다.”라고 안내한다. 사용자는 상세 화면에서 현재 상태를 확인한다.",
    "exceptions": [
      {
        "condition": "필수 입력값이 누락되거나 유효하지 않다.",
        "system_response": "저장하지 않는다.",
        "user_guidance": "품목명과 수량을 확인해 주세요.",
        "recovery": "입력값을 수정하여 다시 제출한다.",
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "condition": "로그인하지 않았거나 요청에 대한 권한이 없다.",
        "system_response": "요청을 거부하고 데이터를 반환하거나 변경하지 않는다.",
        "user_guidance": "접근 권한을 확인해 주세요.",
        "recovery": "로그인한 뒤 권한이 있는 작업을 수행한다.",
        "related_features": [
          "FEAT-001",
          "FEAT-002",
          "FEAT-003",
          "FEAT-004",
          "FEAT-005",
          "FEAT-006",
          "FEAT-007"
        ]
      },
      {
        "condition": "현재 상태에서 허용되지 않는 변경을 요청한다.",
        "system_response": "기존 상태를 유지한다.",
        "user_guidance": "현재 상태에서는 처리할 수 없습니다.",
        "recovery": "상세 화면에서 현재 상태를 확인한다.",
        "related_features": [
          "FEAT-002",
          "FEAT-003",
          "FEAT-004",
          "FEAT-005",
          "FEAT-006"
        ]
      }
    ],
    "open_considerations": [
      "목록은 신청 ID 내림차순으로 정렬한다."
    ]
  },
  "data_rules": {
    "fields": [
      {
        "name": "신청 ID",
        "purpose": "신청 식별",
        "source": "서버 자동 생성",
        "format_and_structure": "고유 양의 정수",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002",
          "FEAT-003",
          "FEAT-004",
          "FEAT-005",
          "FEAT-006",
          "FEAT-007"
        ]
      },
      {
        "name": "품목명",
        "purpose": "신청 품목 확인",
        "source": "직원 입력",
        "format_and_structure": "문자열, 1~100자",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002",
          "FEAT-007"
        ]
      },
      {
        "name": "수량",
        "purpose": "신청 수량 확인",
        "source": "직원 입력",
        "format_and_structure": "1~100 사이 정수",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002",
          "FEAT-007"
        ]
      },
      {
        "name": "요청자 계정 ID",
        "purpose": "신청 소유권 확인",
        "source": "인증된 사내 계정",
        "format_and_structure": "문자열",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002",
          "FEAT-003",
          "FEAT-007"
        ]
      },
      {
        "name": "신청 상태",
        "purpose": "신청 진행 상태 확인",
        "source": "서버 자동 기록",
        "format_and_structure": "신청 대기, 승인 완료, 반려 완료, 취소 완료, 지급 완료 중 하나",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002",
          "FEAT-003",
          "FEAT-004",
          "FEAT-005",
          "FEAT-006",
          "FEAT-007"
        ]
      }
    ],
    "storage_and_management": "모든 신청 내역은 계속 보관하며 자동 삭제하지 않는다.",
    "input_validation": "품목명은 앞뒤 공백 제거 후 1~100자이며 수량은 1~100 사이 정수다.",
    "error_and_integrity_handling": "저장 실패 시 트랜잭션을 롤백하고 기존 데이터를 유지한다."
  },
  "release_plan": {
    "milestones": [
      {
        "stage": "사내 시범 출시",
        "schedule": "개발 종료 후 2주 이내",
        "owner": "총무팀",
        "deliverable": "사내 웹서비스와 운영 안내서",
        "completion_criteria": "주요 기능 7개와 역할별 권한 테스트가 모두 통과한다."
      }
    ],
    "pre_launch_checks": [
      "필수 입력 검증",
      "타인 신청 접근 차단",
      "상태 변경 및 저장 실패 처리 확인."
    ],
    "post_launch_checks": [
      "출시 4주 후 상태 확인 문의 건수를 집계한다. 측정 대상은 상태 확인 문의 건수이며, 총무 관리자가 집계한다. 출시 후 첫 4주 목표값은 10건 이하이다."
    ],
    "glossary_and_references": [
      {
        "name": "신청 대기",
        "definition": "직원이 신청을 등록하고 관리자가 아직 승인하거나 반려하지 않은 상태다.",
        "url": null
      }
    ]
  }
}
```