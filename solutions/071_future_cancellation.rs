// Reference solution for Exercise 071 - Future Cancellation
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn cancel_unfinished(log: Arc<Mutex<Vec<&'static str>>>) -> Vec<&'static str> {
    let task_log = Arc::clone(&log);
    let work = async move {
        task_log.lock().expect("log poisoned").push("started");
        sleep(Duration::from_millis(100)).await;
        task_log.lock().expect("log poisoned").push("finished");
    };
    let _ = tokio::time::timeout(Duration::from_millis(10), work).await;
    let snapshot = log.lock().expect("log poisoned").clone();
    snapshot
}
