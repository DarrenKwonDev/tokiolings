//! Exercise 103 - Market Data Distribution
//!
//! 학습 목표
//! broadcast 채널로 빠른 구독자와 느린 구독자에게 시세를 fan-out하고, Lagged/Closed를 정확히 보고한다.
//!
//! 요구사항
//! 1. subscriber_count가 0이면 Ok(vec![])를 반환하시오.
//! 2. capacity가 0이면 1로 간주하시오.
//! 3. 구독자 id 0은 지연 없이, id >= 1은 메시지를 받을 때마다 slow_delay_ms만큼 sleep하시오.
//! 4. publisher는 각 quote를 보낸 뒤 publish_interval_ms만큼 sleep하고, 모두 보내면 Sender를 drop하시오.
//! 5. 구독자는 Ok면 received/last_seq 갱신, Lagged(n)이면 lagged_messages += n 후 계속, Closed면 closed_cleanly=true로 종료하시오.
//! 6. 모든 구독자 보고서를 subscriber_id 순서로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Quote/SubscriberReport 타입을 변경하지 마시오.
//! - broadcast 채널을 사용하시오.

use std::time::Duration;
use tokio::sync::broadcast;
use tokio::time::sleep;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Quote {
    pub seq: u64,
    pub price: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SubscriberReport {
    pub subscriber_id: usize,
    pub received: usize,
    pub lagged_messages: u64,
    pub last_seq: Option<u64>,
    pub closed_cleanly: bool,
}

pub async fn distribute(
    quotes: Vec<Quote>,
    subscriber_count: usize,
    capacity: usize,
    publish_interval_ms: u64,
    slow_delay_ms: u64,
) -> Result<Vec<SubscriberReport>, String> {
    let _ = (quotes, subscriber_count, capacity, publish_interval_ms, slow_delay_ms);
    todo!()
}
