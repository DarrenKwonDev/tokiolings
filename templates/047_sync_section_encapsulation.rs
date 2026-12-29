//! Exercise 047 - 동기 함수로 임계 영역 캡슐화
//!
//! 학습 목표
//! std::sync::Mutex 보호 구간을 작은 동기 블록으로 캡슐화해 await 전에 guard를 확실히 해제한다.
//!
//! 요구사항
//! 1. barrier.wait().await으로 모든 참가자가 도착할 때까지 기다리시오.
//! 2. 그 후 counter를 잠그고 1 증가시킨 새 값을 반환하시오.
//! 3. MutexGuard를 await 너머로 유지하지 마시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use std::sync::{Arc, Mutex};
use tokio::sync::Barrier;

pub async fn increment_after_barrier(counter: Arc<Mutex<u64>>, barrier: Arc<Barrier>) -> u64 {
    // Initial buggy version: holds the std MutexGuard across barrier.wait().await,
    // so the returned future is not Send and cannot be spawned.
    let mut guard = counter.lock().expect("mutex poisoned");
    barrier.wait().await;
    *guard += 1;
    *guard
}
