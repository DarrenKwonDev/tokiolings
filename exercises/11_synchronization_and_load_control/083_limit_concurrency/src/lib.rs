//! Exercise 083 - 동시 실행 개수 제한
//!
//! 학습 목표
//! Semaphore로 동시에 실행되는 작업 수를 제한하고, 최대 동시성과 가상 경과 시간이 limit에 맞게 변하는 것을 확인한다.
//!
//! 요구사항
//! 1. limit이 0이면 1로 간주하시오.
//! 2. tasks가 0이면 (0, 0)을 반환하시오.
//! 3. 각 태스크는 owned permit을 획득한 뒤 current를 1 증가시키고 최댓값을 갱신한 뒤 work_ms만큼 sleep하고 current를 1 감소시키시오.
//! 4. (관찰된 최대 동시 실행 수, 경과 가상 시간 ms)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - Semaphore로 동시 실행 수를 제한하시오.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Semaphore;
use tokio::time::{sleep, Duration, Instant};

pub async fn bounded_concurrency(tasks: usize, limit: usize, work_ms: u64) -> (usize, u64) {
    todo!()
}
