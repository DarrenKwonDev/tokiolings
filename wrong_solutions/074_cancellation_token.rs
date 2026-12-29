// Representative WRONG solution for Exercise 074 - CancellationToken
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

pub async fn run_until_cancelled(
    _token: CancellationToken,
    events: Arc<Mutex<Vec<String>>>,
) -> usize {
    // Wrong: ignores the cancellation token and always processes three jobs.
    let mut jobs_done = 0usize;
    for _ in 0..3 {
        jobs_done += 1;
        tokio::task::yield_now().await;
    }
    events.lock().unwrap().push("stopped".to_string());
    jobs_done
}
