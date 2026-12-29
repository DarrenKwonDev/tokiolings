// Reference solution for Exercise 069 - 여러 채널 동시 대기
use tokio::sync::oneshot;
use tokio::time::{sleep, Duration};

pub async fn first_message(
    a_ms: u64,
    a_value: i32,
    b_ms: u64,
    b_value: i32,
) -> (&'static str, i32) {
    let (tx_a, rx_a) = oneshot::channel();
    let (tx_b, rx_b) = oneshot::channel();
    tokio::spawn(async move {
        sleep(Duration::from_millis(a_ms)).await;
        let _ = tx_a.send(a_value);
    });
    tokio::spawn(async move {
        sleep(Duration::from_millis(b_ms)).await;
        let _ = tx_b.send(b_value);
    });

    tokio::select! {
        biased;
        received = rx_a => ("a", received.expect("a sender dropped")),
        received = rx_b => ("b", received.expect("b sender dropped")),
    }
}
