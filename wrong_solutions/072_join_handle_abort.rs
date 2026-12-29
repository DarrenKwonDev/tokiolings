// Representative WRONG solution for Exercise 072 - JoinHandle::abort
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn abort_worker(log: Arc<Mutex<Vec<String>>>) -> (Vec<String>, bool) {
    // Wrong: never aborts; waits the full second and records "finished".
    let task_log = Arc::clone(&log);
    let handle = tokio::spawn(async move {
        task_log.lock().unwrap().push("started".to_string());
        sleep(Duration::from_secs(1)).await;
        task_log.lock().unwrap().push("finished".to_string());
    });
    let cancelled = handle.await.is_err();
    let snapshot = log.lock().unwrap().clone();
    (snapshot, cancelled)
}
