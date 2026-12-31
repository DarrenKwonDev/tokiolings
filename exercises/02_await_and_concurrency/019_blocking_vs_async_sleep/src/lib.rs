//! Exercise 019 - std::thread::sleep과 tokio::time::sleep 비교
//!
//! 학습 목표
//! std::thread::sleep은 실제 벽시계 시간을 소모하고,
//! tokio::time::sleep은 가상 시간으로 제어된다는 차이를 관찰한다.
//!
//! 요구사항
//! 1. blocking_nap(ms)은 std::thread::sleep으로 ms만큼 실제로 잠든 뒤 ms를 반환하시오.
//! 2. async_nap(ms)은 tokio::time::sleep으로 ms만큼 await한 뒤 ms를 반환하시오.
//!
//! 제약 조건
//! - 두 함수 시그니처를 변경하지 마시오.

use std::time::Duration;
use tokio;

pub async fn blocking_nap(ms: u64) -> u64 {
    std::thread::sleep(Duration::from_millis(ms));
    ms
}

pub async fn async_nap(ms: u64) -> u64 {
    tokio::time::sleep(tokio::time::Duration::from_millis(ms)).await;
    ms
}
