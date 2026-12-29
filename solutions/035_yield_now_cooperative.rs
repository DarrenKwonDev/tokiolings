// Reference solution for Exercise 035 - yield_now와 협력적 스케줄링
use std::sync::{Arc, Mutex};

pub async fn interleave(steps: usize) -> Vec<&'static str> {
    let log = Arc::new(Mutex::new(Vec::new()));
    let a_log = Arc::clone(&log);
    let b_log = Arc::clone(&log);
    let a = async move {
        for _ in 0..steps {
            a_log.lock().expect("log poisoned").push("A");
            tokio::task::yield_now().await;
        }
    };
    let b = async move {
        b_log.lock().expect("log poisoned").push("B");
    };
    tokio::join!(a, b);
    let result = log.lock().expect("log poisoned").clone();
    result
}
