// Representative WRONG solution for Exercise 026 - JoinHandle drop과 detach
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use tokio::sync::Notify;

pub async fn detach_and_release(
    log: Arc<Mutex<Vec<String>>>,
    release: Arc<Notify>,
) -> Vec<String> {
    let task_log = Arc::clone(&log);
    let task_release = Arc::clone(&release);
    let handle = tokio::spawn(async move {
        task_release.notified().await;
        task_log.lock().unwrap().push("done".to_string());
    });
    // Wrong: abort() cancels the task; dropping a handle alone would not.
    handle.abort();
    drop(handle);
    release.notify_one();
    tokio::task::yield_now().await;
    let snapshot = log.lock().unwrap().clone();
    snapshot
}
