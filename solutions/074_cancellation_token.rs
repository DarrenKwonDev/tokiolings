// Reference solution for Exercise 074 - CancellationToken
use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

pub async fn run_until_cancelled(
    token: CancellationToken,
    events: Arc<Mutex<Vec<String>>>,
) -> usize {
    let mut jobs_done = 0usize;
    loop {
        if token.is_cancelled() {
            break;
        }
        jobs_done += 1;
        tokio::task::yield_now().await;
    }
    events.lock().expect("events poisoned").push("stopped".to_string());
    jobs_done
}
