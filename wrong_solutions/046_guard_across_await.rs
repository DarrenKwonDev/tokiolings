// Representative WRONG solution for Exercise 046 - await를 가로지르는 MutexGuard
// This file exists only for grader verification; it must fail the tests.
use std::sync::Arc;
use tokio::sync::{Mutex, Notify};

pub async fn update_across_await(mutex: Arc<Mutex<i32>>, gate: Arc<Notify>) -> i32 {
    // Wrong: releases the lock before awaiting the gate.
    {
        let mut guard = mutex.lock().await;
        *guard += 1;
    }
    gate.notified().await;
    let mut guard = mutex.lock().await;
    *guard += 1;
    *guard
}
