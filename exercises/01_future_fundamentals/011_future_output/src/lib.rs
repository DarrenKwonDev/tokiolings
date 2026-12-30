//! Exercise 011 - Future의 Output
//!
//! 학습 목표
//! 서로 다른 Output 타입을 가진 async fn들을 await해 QuoteSnapshot으로 조합한다.
//!
//! 요구사항
//! 1. last_price(), symbol(), halted()를 각각 await하시오.
//! 2. 그 Output들을 QuoteSnapshot { price, symbol, halted }로 조합해 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 세 async fn, QuoteSnapshot 정의를 변경하지 마시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct QuoteSnapshot {
    pub price: i64,
    pub symbol: &'static str,
    pub halted: bool,
}

async fn last_price() -> i64 {
    42_000
}

async fn symbol() -> &'static str {
    "SOL-PERP"
}

async fn halted() -> bool {
    false
}

pub async fn fetch_snapshot() -> QuoteSnapshot {
    let price = last_price().await;
    let symbol = symbol().await;
    let halted = halted().await;
    QuoteSnapshot {
        price,
        symbol,
        halted,
    }
}
