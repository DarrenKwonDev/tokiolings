//! Exercise 128 - 5분 봉을 15분·1시간 봉으로 롤업
//!
//! 학습 목표
//! 5분 봉 목록을 지정 간격(15m/30m/1h) 버킷으로 합쳐 open=첫 봉 open, close=마지막 봉 close, high/low/거래량/테이커 합계를 계산한다.
//!
//! 요구사항
//! 1. interval_ms가 0 이하이거나 BASE_BUCKET_MS(300_000)의 배수가 아니면 빈 Vec을 반환하시오.
//! 2. 각 5분 봉을 market별로 interval_ms 버킷(bucket_start_ms.div_euclid(interval_ms) * interval_ms)에 넣고, 입력 순서와 무관하게 bucket_start_ms가 가장 작은 봉의 open, 가장 큰 봉의 close를 쓰시오.
//! 3. high는 모든 봉의 high 최대, low는 최소, volume/quote_volume/trade_count/taker 관련 필드는 합으로 채우시오.
//! 4. 결과는 market 오름차순, 같은 market에서는 새 bucket_start_ms 오름차순으로 정렬하시오. 5분 봉이 하나도 없는 간격 버킷은 만들지 마시오.
//!
//! 제약 조건
//! - Bar 구조체와 함수 시그니처를 변경하지 마시오.
//! - 결손 5분 봉을 0 거래량으로 합성하지 마시오.

use std::collections::BTreeMap;
pub const BASE_BUCKET_MS: i64 = 300_000;

#[derive(Debug, Clone, PartialEq)]
pub struct Bar {
    pub market: String,
    pub bucket_start_ms: i64,
    pub open: f64,
    pub high: f64,
    pub low: f64,
    pub close: f64,
    pub volume: f64,
    pub quote_volume: f64,
    pub trade_count: u64,
    pub taker_buy_volume: f64,
    pub taker_sell_volume: f64,
    pub taker_buy_quote_volume: f64,
    pub taker_sell_quote_volume: f64,
}

pub fn rollup_bars(bars5m: &[Bar], interval_ms: i64) -> Vec<Bar> {
    todo!()
}
