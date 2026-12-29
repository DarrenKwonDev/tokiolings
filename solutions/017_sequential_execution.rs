// Reference solution for Exercise 017 - Sequential Execution
use std::sync::{Arc, Mutex};

async fn job(log: Arc<Mutex<Vec<String>>>, name: &'static str, value: i32) -> i32 {
    log.lock().unwrap().push(format!("{name}_start"));
    tokio::task::yield_now().await;
    log.lock().unwrap().push(format!("{name}_end"));
    value
}

pub async fn run_sequential(log: Arc<Mutex<Vec<String>>>) -> Vec<i32> {
    let a = job(log.clone(), "A", 1).await;
    let b = job(log.clone(), "B", 2).await;
    vec![a, b]
}
