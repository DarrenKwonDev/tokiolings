// Reference solution for Exercise 040 - Send bound
use std::sync::{Arc, Mutex};
use tokio::task::JoinHandle;

pub fn spawn_increment(counter: Arc<Mutex<i32>>) -> JoinHandle<i32> {
    tokio::spawn(async move {
        let updated = {
            let mut guard = counter.lock().expect("mutex poisoned");
            *guard += 1;
            *guard
        };
        // The guard is gone before this await, so the future stays Send.
        tokio::task::yield_now().await;
        updated
    })
}
