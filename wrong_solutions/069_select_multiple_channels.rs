// Representative WRONG solution for Exercise 069 - 여러 채널 동시 대기
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::oneshot;
use tokio::time::{sleep, Duration};

pub async fn first_message(
    a_ms: u64,
    a_value: i32,
    _b_ms: u64,
    b_value: i32,
) -> (&'static str, i32) {
    // Wrong: always waits for channel A and ignores channel B's arrival time.
    let (tx_a, rx_a) = oneshot::channel();
    let (tx_b, rx_b) = oneshot::channel();
    tokio::spawn(async move {
        sleep(Duration::from_millis(a_ms)).await;
        let _ = tx_a.send(a_value);
    });
    tokio::spawn(async move {
        sleep(Duration::from_millis(_b_ms)).await;
        let _ = tx_b.send(b_value);
    });
    drop(rx_b);
    ("a", rx_a.await.unwrap())
}
