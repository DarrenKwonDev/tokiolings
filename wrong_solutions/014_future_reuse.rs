// Representative WRONG solution for Exercise 014 - Future의 중복 사용 및 소비
// This file exists only for grader verification; it must fail the tests.
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn next_value(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn consume_two(counter: Arc<AtomicUsize>) -> (usize, usize) {
    // Wrong: awaits only once and reuses the first value.
    let first = next_value(counter).await;
    (first, first)
}
