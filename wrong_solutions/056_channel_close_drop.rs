// Representative WRONG solution for Exercise 056 - 채널 종료와 Drop
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn collect_after_close(values: Vec<i32>) -> (Vec<i32>, bool) {
    // Wrong: try_recv returns Empty while the producer is still running, and the
    // function never waits for the None ("closed") signal.
    let (tx, mut rx) = mpsc::channel(2);
    tokio::spawn(async move {
        for value in values {
            if tx.send(value).await.is_err() {
                break;
            }
        }
    });
    let mut collected = Vec::new();
    while let Ok(value) = rx.try_recv() {
        collected.push(value);
    }
    (collected, false)
}
