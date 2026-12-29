// Reference solution for Exercise 044 - Arc<Mutex<T>>
use std::sync::{Arc, Mutex};

pub async fn concurrent_append(workers: usize, per_worker: usize) -> Vec<usize> {
    let shared = Arc::new(Mutex::new(Vec::new()));
    let mut handles = Vec::with_capacity(workers);
    for worker in 0..workers {
        let log = Arc::clone(&shared);
        handles.push(tokio::spawn(async move {
            for _ in 0..per_worker {
                tokio::task::yield_now().await;
                log.lock().expect("log mutex poisoned").push(worker);
            }
        }));
    }
    for handle in handles {
        handle.await.expect("worker task panicked");
    }
    let result = shared.lock().expect("log mutex poisoned").clone();
    result
}
