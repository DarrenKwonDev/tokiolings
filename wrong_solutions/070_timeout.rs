// Representative WRONG solution for Exercise 070 - Timeout
// This file exists only for grader verification; it must fail the tests.
use tokio::time::{sleep, Duration};

pub async fn with_timeout(work_ms: u64, _limit_ms: u64) -> Result<&'static str, &'static str> {
    // Wrong: never enforces the time limit.
    sleep(Duration::from_millis(work_ms)).await;
    Ok("done")
}
