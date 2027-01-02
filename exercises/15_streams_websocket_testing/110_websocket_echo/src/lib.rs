//! Exercise 110 - WebSocket 에코 클라이언트
//!
//! 학습 목표
//! tokio-tungstenite로 ws://addr에 접속해 Text 메시지를 보내고, 서버가 돌려준 첫 Text 메시지를 반환한다.
//!
//! 요구사항
//! 1. ws://{addr} 형식의 URL로 접속하시오.
//! 2. payload를 Text 메시지로 보내시오.
//! 3. 서버가 보낸 첫 Text 메시지 내용을 String으로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 연결/송신/수신 오류는 Err(String)으로 반환하시오.

use futures_util::{SinkExt, StreamExt};
use tokio_tungstenite::tungstenite::Message;
use std::net::SocketAddr;

pub async fn echo_once(addr: SocketAddr, payload: &str) -> Result<String, String> {
    let _ = (addr, payload);
    todo!()
}
