// Representative WRONG solution for Exercise 071 - Future Cancellation
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn cancel_unfinished(log: Arc<Mutex<Vec<&'static str>>>) -> Vec<&'static str> {
    // Wrong: awaits the work to completion, so "finished" is recorded.
    let task_log = Arc::clone(&log);
    let work = async move {
        task_log.lock().unwrap().push("started");
        sleep(Duration::from_millis(100)).await;
        task_log.lock().unwrap().push("finished");
    };
    work.await;
    let snapshot = log.lock().unwrap().clone();
    snapshot
}
