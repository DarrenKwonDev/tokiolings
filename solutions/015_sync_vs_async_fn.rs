// Reference solution for Exercise 015 - 일반 함수와 async 함수 비교
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn mark(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub fn normal_call(counter: Arc<AtomicUsize>) -> usize {
    let future = mark(counter.clone());
    drop(future);
    counter.load(Ordering::SeqCst)
}

pub async fn async_call(counter: Arc<AtomicUsize>) -> usize {
    mark(counter).await
}
