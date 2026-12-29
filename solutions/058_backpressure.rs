// Reference solution for Exercise 058 - Backpressure
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn backpressure_probe(capacity: usize, items: usize) -> (usize, usize) {
    let capacity = capacity.max(1);
    let (tx, mut rx) = mpsc::channel::<usize>(capacity);
    let sent = Arc::new(AtomicUsize::new(0));
    let producer_sent = Arc::clone(&sent);
    let producer = tokio::spawn(async move {
        for item in 0..items {
            if tx.send(item).await.is_err() {
                break;
            }
            producer_sent.fetch_add(1, Ordering::SeqCst);
        }
    });

    // Let the producer run until it either finishes or blocks on a full channel.
    tokio::task::yield_now().await;
    let sent_before_consuming = sent.load(Ordering::SeqCst);

    let mut received = 0usize;
    while rx.recv().await.is_some() {
        received += 1;
    }
    producer.await.expect("producer task panicked");
    (sent_before_consuming, received)
}
