// Reference solution for Exercise 070 - Timeout
use tokio::time::{sleep, Duration};

pub async fn with_timeout(work_ms: u64, limit_ms: u64) -> Result<&'static str, &'static str> {
    let work = async {
        sleep(Duration::from_millis(work_ms)).await;
        "done"
    };
    match tokio::time::timeout(Duration::from_millis(limit_ms), work).await {
        Ok(value) => Ok(value),
        Err(_elapsed) => Err("timeout"),
    }
}
