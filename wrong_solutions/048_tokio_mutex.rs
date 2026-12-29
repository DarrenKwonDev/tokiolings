// Representative WRONG solution for Exercise 048 - tokio::sync::Mutex
// This file exists only for grader verification; it must fail the tests.
use std::sync::Arc;
use tokio::sync::Mutex;

pub async fn tokio_mutex_increment(mutex: Arc<Mutex<u64>>, rounds: usize) -> u64 {
    // Wrong: releases the guard before yield and only increments once per round.
    for _ in 0..rounds {
        let mut guard = mutex.lock().await;
        *guard += 1;
        drop(guard);
        tokio::task::yield_now().await;
    }
    let value = *mutex.lock().await;
    value
}
