// Reference solution for Exercise 018 - 비동기 sleep
use tokio::time::{sleep, Duration};

pub async fn wait_and_return(ms: u64, value: i32) -> i32 {
    sleep(Duration::from_millis(ms)).await;
    value
}
