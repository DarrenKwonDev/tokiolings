//! Exercise 127 - 체결 틱→5분 봉 OHLCV 집계
//!
//! 학습 목표
//! 체결 틱 목록에서 창 안의 틱만 골라 시장별 5분 OHLCV 봉을 만든다. open/close는 정렬 키, 거래량·테이커 비율은 합산 규칙을 따른다.
//!
//! 요구사항
//! 1. window_start_ms <= event_ts_ms < window_end_ms인 체결만 사용하시오.
//! 2. bucket_start_ms = event_ts_ms.div_euclid(300_000) * 300_000으로 버킷을 나누고, (market, bucket_start_ms)별로 봉을 만드시오.
//! 3. open/close는 (event_ts_ms, received_ts_us, seq) 순서에서 가장 작은/큰 체결의 price로 정하시오. 입력 순서에 의존하면 안 된다.
//! 4. high/low는 가격 최대/최소, volume은 qty 합, quote_volume은 price*qty 합, trade_count는 체결 수로 채우시오.
//! 5. side == Side::Buy인 체결의 qty/quote를 taker_buy_volume/taker_buy_quote_volume에, Side::Sell은 taker_sell_volume/taker_sell_quote_volume에 합산하시오.
//! 6. 결과는 market 오름차순, 같은 market에서는 bucket_start_ms 오름차순으로 정렬하시오. 체결이 없는 버킷은 만들지 마시오.
//!
//! 제약 조건
//! - Bar/Trade 구조체와 함수 시그니처를 변경하지 마시오.
//! - 빈 버킷을 0 거래량으로 합성하지 마시오.

use std::collections::BTreeMap;
pub const BASE_BUCKET_MS: i64 = 300_000;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone)]
pub struct Trade {
    pub market: String,
    pub event_ts_ms: i64,
    pub received_ts_us: i64,
    pub seq: u64,
    pub price: f64,
    pub qty: f64,
    pub side: Side,
}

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

pub fn aggregate_5m(trades: &[Trade], window_start_ms: i64, window_end_ms: i64) -> Vec<Bar> {
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
type OrderKey = (i64, i64, u64);

struct Acc {
    open_key: OrderKey,
    close_key: OrderKey,
    open: f64,
    high: f64,
    low: f64,
    close: f64,
    volume: f64,
    quote_volume: f64,
    trade_count: u64,
    taker_buy_volume: f64,
    taker_sell_volume: f64,
    taker_buy_quote_volume: f64,
    taker_sell_quote_volume: f64,
}
