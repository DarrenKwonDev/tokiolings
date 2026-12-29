// Reference solution for Exercise 046 - await를 가로지르는 MutexGuard
use std::sync::Arc;
use tokio::sync::{Mutex, Notify};

pub async fn update_across_await(mutex: Arc<Mutex<i32>>, gate: Arc<Notify>) -> i32 {
    let mut guard = mutex.lock().await;
    *guard += 1;
    // The guard stays alive across this await; other lockers must wait.
    gate.notified().await;
    *guard += 1;
    *guard
}
