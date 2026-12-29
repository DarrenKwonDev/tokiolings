//! Exercise 070 - Timeout
//!
//! 학습 목표
//! tokio::time::timeout으로 작업 시간을 제한하고 Ok/Err로 변환한다.
//!
//! 요구사항
//! 1. work_ms만큼 sleep한 뒤 "done"을 반환하는 작업을 만드시오.
//! 2. limit_ms 안에 끝나면 Ok("done"), 초과하면 Err("timeout")을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::time::{sleep, Duration};

pub async fn with_timeout(work_ms: u64, limit_ms: u64) -> Result<&'static str, &'static str> {
    todo!()
}
