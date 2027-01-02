//! Exercise 111 - 실시간 시세 WebSocket 구독
//!
//! 학습 목표
//! 로컬 mock 거래소 WebSocket에 접속해 JSON tick을 실시간으로 받아 요청한 symbol의 tick만 count개 모아 반환한다.
//!
//! 요구사항
//! 1. count == 0이면 연결하지 않고 Ok(Vec::new())를 반환하시오.
//! 2. ws://{addr}에 접속해 Text 프레임을 Tick { symbol, price, qty }로 역직렬화하시오.
//! 3. tick.symbol == symbol인 tick만 순서대로 모으시오.
//! 4. count개를 모으면 반환하고, 연결이 먼저 닫히면 Err를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Tick 필드를 변경하지 마시오.
//! - JSON 파싱 실패나 WebSocket 오류는 Err(String)으로 반환하시오.

use futures_util::StreamExt;
use tokio_tungstenite::tungstenite::Message;
use serde::Deserialize;
use std::net::SocketAddr;

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Tick {
    pub symbol: String,
    pub price: f64,
    pub qty: f64,
}

pub async fn collect_ticks(
    addr: SocketAddr,
    symbol: &str,
    count: usize,
) -> Result<Vec<Tick>, String> {
    let _ = (addr, symbol, count);
    todo!()
}
