// Reference solution for Exercise 053 - send와 recv
use tokio::sync::mpsc;

pub async fn pipeline(values: Vec<i32>) -> Vec<i32> {
    let (tx, mut rx) = mpsc::channel(4);
    let producer = tokio::spawn(async move {
        for value in values {
            if tx.send(value * 3).await.is_err() {
                break;
            }
        }
        // tx is dropped here, closing the channel.
    });
    let mut results = Vec::new();
    while let Some(value) = rx.recv().await {
        results.push(value);
    }
    producer.await.expect("producer task panicked");
    results
}
