// Representative WRONG solution for Exercise 035 - yield_now와 협력적 스케줄링
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};

pub async fn interleave(steps: usize) -> Vec<&'static str> {
    // Wrong: no yield_now, so A runs all its steps before B gets polled.
    let log = Arc::new(Mutex::new(Vec::new()));
    let a_log = Arc::clone(&log);
    let b_log = Arc::clone(&log);
    let a = async move {
        for _ in 0..steps {
            a_log.lock().unwrap().push("A");
        }
    };
    let b = async move {
        b_log.lock().unwrap().push("B");
    };
    tokio::join!(a, b);
    let result = log.lock().unwrap().clone();
    result
}
