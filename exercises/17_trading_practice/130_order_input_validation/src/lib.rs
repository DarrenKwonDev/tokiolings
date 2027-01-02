//! Exercise 130 - 주문·계좌 입력 검증 규칙
//!
//! 학습 목표
//! 네트워크 호출 전에 주문 수량·가격 문자열, 클라이언트 주문 ID, 계좌 번호, 페이지 limit을 검증하는 공통 규칙을 구현한다.
//!
//! 요구사항
//! 1. validate_positive_decimal(value, field, max_scale)는 위 십진수 규칙을 모두 만족하면 Ok, 아니면 Err를 반환하시오.
//! 2. validate_client_order_id(id)는 빈 문자열·36바이트 초과·허용 문자 외 문자가 있으면 Err를 반환하시오.
//! 3. validate_account_seq(seq)는 None 또는 1..=9999만 Ok로 허용하시오.
//! 4. validate_main_account(seq)는 None 또는 Some(1)만 Ok로 허용하시오.
//! 5. validate_limit(limit, min, max, name)는 None 또는 min..=max만 Ok로 허용하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 오류 메시지 형식은 자유지만 Err를 반환해야 합니다.

pub fn validate_positive_decimal(
    value: &str,
    field: &str,
    max_scale: Option<usize>,
) -> Result<(), String> {
    todo!()
}

pub fn validate_client_order_id(id: &str) -> Result<(), String> {
    todo!()
}

pub fn validate_account_seq(account_seq: Option<i64>) -> Result<(), String> {
    todo!()
}

pub fn validate_main_account(account_seq: Option<i64>) -> Result<(), String> {
    todo!()
}

pub fn validate_limit(
    limit: Option<u32>,
    min: u32,
    max: u32,
    name: &str,
) -> Result<(), String> {
    todo!()
}
