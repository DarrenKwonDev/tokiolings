// Representative WRONG solution for Exercise 019 - std::thread::sleep과 tokio::time::sleep 비교
// This file exists only for grader verification; it must fail the tests.
use std::time::Duration;

pub async fn blocking_nap(ms: u64) -> u64 {
    // Wrong: does not block the OS thread at all.
    tokio::task::yield_now().await;
    ms
}

pub async fn async_nap(ms: u64) -> u64 {
    // Wrong: blocks the runtime thread with a synchronous sleep.
    std::thread::sleep(Duration::from_millis(ms));
    ms
}
