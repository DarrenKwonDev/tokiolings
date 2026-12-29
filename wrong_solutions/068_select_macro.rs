// Representative WRONG solution for Exercise 068 - tokio::select!
// This file exists only for grader verification; it must fail the tests.
use tokio::time::{sleep, Duration};

pub async fn first_ready(a_ms: u64, _b_ms: u64) -> &'static str {
    // Wrong: always waits for a and reports "a".
    sleep(Duration::from_millis(a_ms)).await;
    "a"
}
