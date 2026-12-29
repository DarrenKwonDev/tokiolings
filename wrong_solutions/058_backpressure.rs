// Representative WRONG solution for Exercise 058 - Backpressure
// This file exists only for grader verification; it must fail the tests.
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn backpressure_probe(capacity: usize, items: usize) -> (usize, usize) {
    // Wrong: an unbounded channel lets the producer run through every item before
    // the consumer starts, so no backpressure is ever observed.
    let _ = capacity;
    let (tx, mut rx) = mpsc::unbounded_channel::<usize>();
    let sent = Arc::new(AtomicUsize::new(0));
    let producer_sent = Arc::clone(&sent);
    let producer = tokio::spawn(async move {
        for item in 0..items {
            if tx.send(item).is_ok() {
                producer_sent.fetch_add(1, Ordering::SeqCst);
            }
        }
    });
    tokio::task::yield_now().await;
    let before = sent.load(Ordering::SeqCst);
    let mut received = 0usize;
    while rx.recv().await.is_some() {
        received += 1;
    }
    producer.await.unwrap();
    (before, received)
}
