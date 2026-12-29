//! Exercise 106 - 지수 백오프 주문 재시도와 가상 시간 테스트
//!
//! 학습 목표
//! 주문 시도 결과 슬라이스를 받아 실패 시 base_delay * 2^attempt 만큼 sleep한 뒤 재시도하고, 성공한 시도 인덱스(0-based) 또는 Err("exhausted")를 반환한다.
//!
//! 요구사항
//! 1. outcomes가 비어 있으면 Err("exhausted")를 반환하시오.
//! 2. outcomes[i]가 true이면 i를 Ok(i)로 반환하시오.
//! 3. i번째 실패 후 다음 시도가 있으면 base_delay * 2^i 만큼 sleep하시오.
//! 4. 마지막 시도가 실패하면 추가 sleep 없이 Err("exhausted")를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - std::thread::sleep을 사용하지 마시오.

use std::time::Duration;

pub async fn retry_order(outcomes: &[bool], base_delay: Duration) -> Result<usize, &'static str> {
    let _ = (outcomes, base_delay);
    todo!()
}
