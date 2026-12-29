// Representative WRONG solution for Exercise 066 - Channel Selection
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn select_merge(a: Vec<i32>, _b: Vec<i32>) -> Vec<i32> {
    // Wrong: drains channel A only; channel B's values are never collected.
    let (tx_a, mut rx_a) = mpsc::channel::<i32>(4);
    let (tx_b, _rx_b) = mpsc::channel::<i32>(4);
    let producer_a = tokio::spawn(async move {
        for value in a {
            let _ = tx_a.send(value).await;
        }
    });
    drop(tx_b);
    let mut out = Vec::new();
    while let Some(value) = rx_a.recv().await {
        out.push(value * 10);
    }
    producer_a.await.unwrap();
    out
}
