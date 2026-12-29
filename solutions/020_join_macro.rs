// Reference solution for Exercise 020 - tokio::join!
use tokio::time::{sleep, Duration, Instant};

async fn delayed(ms: u64) -> u64 {
    sleep(Duration::from_millis(ms)).await;
    ms
}

pub async fn join_sleeps(a_ms: u64, b_ms: u64) -> (u64, u64, u64) {
    let start = Instant::now();
    let (a, b) = tokio::join!(delayed(a_ms), delayed(b_ms));
    (a, b, start.elapsed().as_millis() as u64)
}
