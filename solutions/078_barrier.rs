// Reference solution for Exercise 078 - Barrier
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Barrier;
use tokio::time::{sleep, Duration};

pub async fn synchronized_arrivals(workers: usize) -> Vec<usize> {
    if workers == 0 {
        return Vec::new();
    }
    let arrived = Arc::new(AtomicUsize::new(0));
    let barrier = Arc::new(Barrier::new(workers));
    let mut handles = Vec::with_capacity(workers);

    for index in 0..workers {
        let arrived = Arc::clone(&arrived);
        let barrier = Arc::clone(&barrier);
        let delay = (index as u64 + 1) * 10;
        handles.push(tokio::spawn(async move {
            sleep(Duration::from_millis(delay)).await;
            arrived.fetch_add(1, Ordering::SeqCst);
            barrier.wait().await;
            arrived.load(Ordering::SeqCst)
        }));
    }

    let mut results = Vec::with_capacity(workers);
    for handle in handles {
        results.push(handle.await.expect("worker task panicked"));
    }
    results
}
