// Representative WRONG solution for Exercise 047 - 동기 함수로 임계 영역 캡슐화
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use tokio::sync::Barrier;

pub async fn increment_after_barrier(counter: Arc<Mutex<u64>>, barrier: Arc<Barrier>) -> u64 {
    // Wrong: still holds the std MutexGuard across the barrier await.
    let mut guard = counter.lock().unwrap();
    barrier.wait().await;
    *guard += 1;
    *guard
}
