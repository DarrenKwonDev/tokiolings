// Reference solution for Exercise 068 - tokio::select!
use tokio::time::{sleep, Duration};

pub async fn first_ready(a_ms: u64, b_ms: u64) -> &'static str {
    tokio::select! {
        _ = sleep(Duration::from_millis(a_ms)) => "a",
        _ = sleep(Duration::from_millis(b_ms)) => "b",
    }
}
