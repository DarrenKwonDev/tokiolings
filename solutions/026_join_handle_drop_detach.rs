// Reference solution for Exercise 026 - JoinHandle drop과 detach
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
        task_log.lock().expect("log poisoned").push("done".to_string());
    });
    // Dropping a JoinHandle detaches the task; it does NOT cancel it.
    drop(handle);
    release.notify_one();
    // Let the detached task run to completion before reading the log.
    tokio::task::yield_now().await;
    let snapshot = log.lock().expect("log poisoned").clone();
    snapshot
}
