//! Exercise 103 - select!로 시세 지연(stale) 감지
//!
//! 학습 목표
//! mpsc 시세 채널에서 max_gap 안에 다음 tick이 오면 Ok(price), 채널이 닫히면 Err("closed"), 시간이 지나면 Err("stale")을 반환한다.
//!
//! 요구사항
//! 1. Ok(tick)이면 Ok(price)를 반환하시오.
//! 2. 채널이 닫혀 recv가 None이면 Err("closed")를 반환하시오.
//! 3. max_gap이 지나면 Err("stale")을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - tokio::time::timeout 없이 select!로 구현하시오.

use std::time::Duration;
use tokio::sync::mpsc;

pub async fn next_tick_or_stale(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
) -> Result<i64, &'static str> {
    let _ = (rx, max_gap);
    todo!()
}
