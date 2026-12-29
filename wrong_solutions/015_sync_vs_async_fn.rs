// Representative WRONG solution for Exercise 015 - 일반 함수와 async 함수 비교
// This file exists only for grader verification; it must fail the tests.
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn mark(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub fn normal_call(counter: Arc<AtomicUsize>) -> usize {
    // Wrong: executes the side effect synchronously in a normal function.
    let _ = counter.fetch_add(1, Ordering::SeqCst);
    counter.load(Ordering::SeqCst)
}

pub async fn async_call(counter: Arc<AtomicUsize>) -> usize {
    mark(counter).await
}
