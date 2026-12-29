// Reference solution for Exercise 072 - JoinHandle::abort
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn abort_worker(log: Arc<Mutex<Vec<String>>>) -> (Vec<String>, bool) {
    let task_log = Arc::clone(&log);
    let handle = tokio::spawn(async move {
        task_log.lock().expect("log poisoned").push("started".to_string());
        sleep(Duration::from_secs(1)).await;
        task_log.lock().expect("log poisoned").push("finished".to_string());
    });

    // Give the task one poll so it records "started" and parks on sleep.
    tokio::task::yield_now().await;
    handle.abort();

    let cancelled = match handle.await {
        Ok(()) => false,
        Err(join_error) => join_error.is_cancelled(),
    };
    let snapshot = log.lock().expect("log poisoned").clone();
    (snapshot, cancelled)
}
