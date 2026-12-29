//! Exercise 101 - StreamExt로 큰 체결만 필터링
//!
//! 학습 목표
//! 체결 리스트 (price, qty)를 Stream으로 바꿔 min_qty 이상인 체결만 순서를 유지해 async로 반환한다.
//!
//! 요구사항
//! 1. 입력 trades의 순서를 유지하시오.
//! 2. qty >= min_qty인 체결만 반환하시오.
//! 3. 빈 입력은 빈 Vec을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 입력을 정렬하거나 중복을 제거하지 마시오.

use futures_util::StreamExt;

pub async fn filter_large_trades(trades: Vec<(i64, u64)>, min_qty: u64) -> Vec<(i64, u64)> {
    let _ = (trades, min_qty);
    todo!()
}
