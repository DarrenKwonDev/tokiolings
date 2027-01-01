//! Exercise 075 - 여러 채널 동시 대기
//!
//! 학습 목표
//! select!로 두 oneshot 응답 채널을 동시에 기다리고, 먼저 도착한 메시지의 출처와 값을 반환한다.
//!
//! 요구사항
//! 1. a_ms 후 a_value를 보내는 태스크와 b_ms 후 b_value를 보내는 태스크를 spawn하시오.
//! 2. select!로 먼저 도착한 응답을 기다려 ("a", a_value) 또는 ("b", b_value)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::oneshot;
use tokio::time::{sleep, Duration};

pub async fn first_message(
    a_ms: u64,
    a_value: i32,
    b_ms: u64,
    b_value: i32,
) -> (&'static str, i32) {
    todo!()
}
