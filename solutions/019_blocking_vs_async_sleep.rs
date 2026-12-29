// Reference solution for Exercise 019 - std::thread::sleep과 tokio::time::sleep 비교
use std::time::Duration;

pub async fn blocking_nap(ms: u64) -> u64 {
    std::thread::sleep(Duration::from_millis(ms));
    ms
}

pub async fn async_nap(ms: u64) -> u64 {
    tokio::time::sleep(Duration::from_millis(ms)).await;
    ms
}
