// Reference solution for Exercise 010 - Lazy Execution
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn record(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn run_lazy(counter: Arc<AtomicUsize>, run: bool) -> usize {
    let future = record(counter.clone());
    if run {
        let _ = future.await;
    }
    counter.load(Ordering::SeqCst)
}
