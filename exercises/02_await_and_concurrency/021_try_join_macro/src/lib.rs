//! Exercise 021 - tokio::try_join!
//!
//! 학습 목표
//! tokio::try_join!으로 가격과 포지션 조회를 동시에 실행하고,
//! 첫 오류가 나면 나머지를 기다리지 않고 반환한다.
//!
//! 요구사항
//! 1. fetch_price(symbol)과 fetch_position(account)을 tokio::try_join!으로 동시에 실행하시오.
//! 2. 둘 다 성공하면 Ok((가격, 포지션 수량))을 반환하시오.
//! 3. 어느 한쪽이 Err이면 그 Err를 반환하고, 늦게 끝나는 다른 조회는 기다리지 마시오.
//!
//! 제약 조건
//! - 함수 시그니처와 fetch_price, fetch_position 함수를 변경하지 마시오.

use tokio::time::{sleep, Duration};

async fn fetch_price(symbol: &str) -> Result<i64, &'static str> {
    sleep(Duration::from_millis(100)).await;
    match symbol {
        "BTC" => Ok(100_000),
        "ETH" => Ok(5_000),
        "SOL" => Ok(200),
        _ => Err("unknown symbol"),
    }
}

async fn fetch_position(account: &str) -> Result<i64, &'static str> {
    sleep(Duration::from_millis(250)).await;
    match account {
        "alice" => Ok(3),
        "bob" => Ok(0),
        "frozen" => Err("account frozen"),
        _ => Err("unknown account"),
    }
}

pub async fn load_order_ticket(symbol: &str, account: &str) -> Result<(i64, i64), &'static str> {
    let res = match tokio::try_join!(fetch_position(account), fetch_price(symbol)) {
        Ok((pos, price)) => Ok((price, pos)),
        Err(err) => Err(err),
    };
    res
}
