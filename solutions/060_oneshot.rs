// Reference solution for Exercise 060 - oneshot
use tokio::sync::oneshot;

pub async fn receive_once(rx: oneshot::Receiver<i32>) -> Result<i32, &'static str> {
    rx.await
        .map(|value| value * 2)
        .map_err(|_| "sender dropped")
}

pub async fn round_trip(value: i32) -> Result<i32, &'static str> {
    let (tx, rx) = oneshot::channel();
    tokio::spawn(async move {
        let _ = tx.send(value + 1);
    });
    receive_once(rx).await
}
