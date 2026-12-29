// Representative WRONG solution for Exercise 040 - Send bound
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use tokio::task::JoinHandle;

pub fn spawn_increment(counter: Arc<Mutex<i32>>) -> JoinHandle<i32> {
    tokio::spawn(async move {
        // Still wrong: the std MutexGuard is held across yield_now().await.
        let mut guard = counter.lock().unwrap();
        let updated = *guard + 1;
        tokio::task::yield_now().await;
        *guard = updated;
        updated
    })
}
