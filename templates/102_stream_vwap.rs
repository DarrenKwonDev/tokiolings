//! Exercise 102 - Stream fold로 VWAP 계산
//!
//! 학습 목표
//! 체결 스트림의 거래량 가중 평균 가격(VWAP)을 StreamExt::fold로 계산한다. 수량 0인 체결은 무시하고 거래량이 없으면 None을 반환한다.
//!
//! 요구사항
//! 1. qty == 0인 체결은 합계에서 제외하시오.
//! 2. notional = sum(price as i128 * qty as i128), volume = sum(qty as u128)을 구하시오.
//! 3. volume이 0이면 None, 아니면 Some(notional as f64 / volume as f64)을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 중간 합을 f64로 누적하지 말고 정수로 합산한 뒤 마지막에 나누시오.

use futures_util::StreamExt;

pub async fn vwap(trades: Vec<(i64, u64)>) -> Option<f64> {
    let _ = trades;
    todo!()
}
