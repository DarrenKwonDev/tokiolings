// Representative WRONG solution for Exercise 020 - tokio::join!
// This file exists only for grader verification; it must fail the tests.
use tokio::time::{sleep, Duration, Instant};

async fn delayed(ms: u64) -> u64 {
    sleep(Duration::from_millis(ms)).await;
    ms
}

pub async fn join_sleeps(a_ms: u64, b_ms: u64) -> (u64, u64, u64) {
    // Wrong: awaits sequentially, so the elapsed time is the sum.
    let start = Instant::now();
    let a = delayed(a_ms).await;
    let b = delayed(b_ms).await;
    (a, b, start.elapsed().as_millis() as u64)
}
