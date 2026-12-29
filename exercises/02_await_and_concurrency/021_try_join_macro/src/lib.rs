//! Exercise 021 - tokio::try_join!
//!
//! 학습 목표
//! try_join!으로 Result Future들을 동시에 실행하고, 첫 오류가 나면 나머지가 취소되어 빨리 반환됨을 확인한다.
//!
//! 요구사항
//! 1. delayed(a_ms, a)와 delayed(b_ms, b)를 try_join!으로 동시에 실행하시오.
//! 2. 성공하면 Ok((a값, b값)), 실패하면 첫 Err를 반환하되, 경과한 가상 시간 ms와 함께 반환하시오.
//! 3. 두 호출이 모두 성공하면 더 오래 걸리는 쪽 시간만 경과해야 하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 delayed 함수를 변경하지 마시오.

use tokio::time::{sleep, Duration, Instant};

pub type PairResult = Result<(i32, i32), &'static str>;

async fn delayed(ms: u64, value: PairResult) -> Result<i32, &'static str> {
    sleep(Duration::from_millis(ms)).await;
    value.map(|(a, _)| a)
}

pub async fn try_collect(
    a_ms: u64,
    a: PairResult,
    b_ms: u64,
    b: PairResult,
) -> (PairResult, u64) {
    todo!()
}
