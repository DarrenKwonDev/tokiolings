// Representative WRONG solution for Exercise 017 - Sequential Execution
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};

async fn job(log: Arc<Mutex<Vec<String>>>, name: &'static str, value: i32) -> i32 {
    log.lock().unwrap().push(format!("{name}_start"));
    tokio::task::yield_now().await;
    log.lock().unwrap().push(format!("{name}_end"));
    value
}

pub async fn run_sequential(log: Arc<Mutex<Vec<String>>>) -> Vec<i32> {
    // Wrong: join! interleaves the two jobs instead of running them sequentially.
    let (a, b) = tokio::join!(job(log.clone(), "A", 1), job(log.clone(), "B", 2));
    vec![a, b]
}
