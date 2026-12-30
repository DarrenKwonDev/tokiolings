//! Exercise 027 - 여러 태스크 생성 및 결과 수집
//!
//! 학습 목표
//! 심볼마다 태스크를 spawn해 시세를 동시에 조회하고, JoinHandle을 입력 순서대로 await해 결과를 수집한다.
//!
//! 요구사항
//! 1. symbols의 각 심볼마다 fetch_quote(symbol)를 실행하는 태스크를 spawn하시오.
//! 2. 모든 JoinHandle을 입력 순서대로 await해 Vec<Quote>로 모으시오.
//! 3. 각 태스크를 spawn한 직후 바로 await하지 마시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Quote, fetch_quote 정의를 변경하지 마시오.

use tokio::time::{sleep, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Quote {
    pub symbol: String,
    pub price: i64,
}

async fn fetch_quote(symbol: String) -> Quote {
    let delay_ms = match symbol.as_str() {
        "BTC" => 30,
        "ETH" => 10,
        "SOL" => 20,
        _ => 0,
    };
    sleep(Duration::from_millis(delay_ms)).await;
    let price = match symbol.as_str() {
        "BTC" => 100_000,
        "ETH" => 5_000,
        "SOL" => 200,
        _ => 0,
    };
    Quote { symbol, price }
}

pub async fn fetch_quotes(symbols: Vec<String>) -> Vec<Quote> {
    todo!()
}
