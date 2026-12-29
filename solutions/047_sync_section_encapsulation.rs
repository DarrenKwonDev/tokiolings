// Reference solution for Exercise 047 - 동기 함수로 임계 영역 캡슐화
use std::sync::{Arc, Mutex};
use tokio::sync::Barrier;

pub async fn increment_after_barrier(counter: Arc<Mutex<u64>>, barrier: Arc<Barrier>) -> u64 {
    barrier.wait().await;
    let updated = {
        let mut guard = counter.lock().expect("mutex poisoned");
        *guard += 1;
        *guard
    };
    updated
}
