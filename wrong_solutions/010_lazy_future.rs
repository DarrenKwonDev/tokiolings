// Representative WRONG solution for Exercise 010 - Lazy Execution
// This file exists only for grader verification; it must fail the tests.
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn record(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn run_lazy(counter: Arc<AtomicUsize>, run: bool) -> usize {
    // Wrong: awaits unconditionally, so the counter changes even when run == false.
    let _ = record(counter.clone()).await;
    counter.load(Ordering::SeqCst)
}
