// Reference solution for Exercise 052 - Sender와 Receiver
use tokio::sync::mpsc;

pub async fn roundtrip_value(value: i32) -> i32 {
    let (tx, mut rx) = mpsc::channel(1);
    tx.send(value * 2).await.expect("receiver dropped");
    rx.recv().await.expect("sender dropped")
}
