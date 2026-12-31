//! Exercise 020 - tokio::join!
//!
//! 학습 목표
//! tokio::join!으로 두 Future를 동시에 진행시키고,
//! 완료 시간이 합이 아니라 최댓값이 됨을 확인한다.
//!
//! 요구사항
//! 1. a_ms와 b_ms 지연을 가진 두 sleep을 tokio::join!으로 동시에 실행하시오.
//! 2. (a_ms, b_ms, 경과한 가상 시간 ms)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 두 sleep을 순차적으로 await하지 마시오.

use tokio::time::{sleep, Duration, Instant};

async fn delayed(ms: u64) -> u64 {
    sleep(Duration::from_millis(ms)).await;
    ms
}

pub async fn join_sleeps(a_ms: u64, b_ms: u64) -> (u64, u64, u64) {
    pub async fn join_sleeps(a_ms: u64, b_ms: u64) -> (u64, u64, u64) {
        let start = Instant::now();
        let (a, b) = tokio::join!(delayed(a_ms), delayed(b_ms));
        (a, b, start.elapsed().as_millis() as u64)
    }
}
