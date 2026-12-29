// Representative WRONG solution for Exercise 018 - 비동기 sleep
// This file exists only for grader verification; it must fail the tests.
use tokio::time::{sleep, Duration};

pub async fn wait_and_return(ms: u64, value: i32) -> i32 {
    // Wrong: yields once but never actually waits for the requested duration.
    let _ = sleep(Duration::from_millis(0));
    tokio::task::yield_now().await;
    value
}
