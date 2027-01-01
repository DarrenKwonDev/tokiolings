//! Exercise 066 - oneshot
//!
//! 학습 목표
//! oneshot 채널로 한 번의 요청/응답을 주고받고, Sender가 drop된 경우를 Result로 처리한다.
//!
//! 요구사항
//! 1. receive_once(rx)는 응답 값을 2배로 만들어 반환하고, Sender가 drop되었으면 Err("sender dropped")를 반환하시오.
//! 2. round_trip(value)은 내부에서 oneshot을 만들고 비동기 태스크가 value + 1을 보내게 한 뒤 receive_once의 결과를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::oneshot;

pub async fn receive_once(rx: oneshot::Receiver<i32>) -> Result<i32, &'static str> {
    todo!()
}

pub async fn round_trip(value: i32) -> Result<i32, &'static str> {
    todo!()
}
