// Representative WRONG solution for Exercise 060 - oneshot
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::oneshot;

pub async fn receive_once(rx: oneshot::Receiver<i32>) -> Result<i32, &'static str> {
    // Wrong: forgets to double the received value.
    rx.await.map_err(|_| "sender dropped")
}

pub async fn round_trip(value: i32) -> Result<i32, &'static str> {
    let (tx, rx) = oneshot::channel();
    tokio::spawn(async move {
        let _ = tx.send(value + 1);
    });
    receive_once(rx).await
}
