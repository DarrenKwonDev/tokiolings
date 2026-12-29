// Representative WRONG solution for Exercise 022 - 순차 실행을 동시 실행으로 변경
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration, Instant};

async fn fetch(id: u32, log: Arc<Mutex<Vec<u32>>>) -> u32 {
    sleep(Duration::from_millis(100)).await;
    log.lock().unwrap().push(id);
    id * 2
}

pub async fn fetch_all(ids: [u32; 3], log: Arc<Mutex<Vec<u32>>>) -> (Vec<u32>, u64) {
    // Still sequential: correctness is fine, but elapsed is 300ms.
    let start = Instant::now();
    let mut results = Vec::with_capacity(3);
    for id in ids {
        results.push(fetch(id, log.clone()).await);
    }
    (results, start.elapsed().as_millis() as u64)
}
