// Representative WRONG solution for Exercise 053 - send와 recv
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn pipeline(values: Vec<i32>) -> Vec<i32> {
    // Wrong: uses try_send without a consumer draining concurrently; values beyond
    // capacity are silently lost.
    let (tx, mut rx) = mpsc::channel(4);
    for value in values {
        if tx.try_send(value * 3).is_err() {
            break;
        }
    }
    let mut results = Vec::new();
    while let Ok(value) = rx.try_recv() {
        results.push(value);
    }
    results
}
