// Representative WRONG solution for Exercise 078 - Barrier
// This file exists only for grader verification; it must fail the tests.
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::time::{sleep, Duration};

pub async fn synchronized_arrivals(workers: usize) -> Vec<usize> {
    // Wrong: yields instead of waiting at a Barrier, so early workers read a partial count.
    if workers == 0 {
        return Vec::new();
    }
    let arrived = Arc::new(AtomicUsize::new(0));
    let mut handles = Vec::with_capacity(workers);
    for index in 0..workers {
        let arrived = Arc::clone(&arrived);
        let delay = (index as u64 + 1) * 10;
        handles.push(tokio::spawn(async move {
            sleep(Duration::from_millis(delay)).await;
            arrived.fetch_add(1, Ordering::SeqCst);
            tokio::task::yield_now().await;
            arrived.load(Ordering::SeqCst)
        }));
    }
    let mut results = Vec::new();
    for handle in handles {
        results.push(handle.await.unwrap());
    }
    results
}
