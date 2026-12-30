//! Exercise 029 - JoinSet
//!
//! 학습 목표
//! JoinSet으로 여러 시세 조회 태스크를 동시에 실행하고 완료되는 대로 결과를 수집한다.
//!
//! 요구사항
//! 1. markets의 각 시장마다 fetch_ticker(market)를 실행하는 태스크를 JoinSet에 spawn하시오.
//! 2. join_next로 모든 결과를 수집해 Vec<Ticker>로 반환하시오.
//! 3. 빈 입력이면 빈 Vec을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Ticker, fetch_ticker 정의를 변경하지 마시오.
//! - 완료 순서는 보장되지 않으므로 반환 순서를 가정하지 마시오.

use tokio::task::JoinSet;
use tokio::time::{sleep, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Ticker {
    pub market: String,
    pub last: i64,
}

async fn fetch_ticker(market: String) -> Ticker {
    let delay_ms = match market.as_str() {
        "BTC" => 30,
        "ETH" => 10,
        "SOL" => 20,
        _ => 0,
    };
    sleep(Duration::from_millis(delay_ms)).await;
    let last = match market.as_str() {
        "BTC" => 100_000,
        "ETH" => 5_000,
        "SOL" => 200,
        _ => 0,
    };
    Ticker { market, last }
}

pub async fn fetch_all_tickers(markets: Vec<String>) -> Vec<Ticker> {
    todo!()
}
