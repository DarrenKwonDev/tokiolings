// Representative WRONG solution for Exercise 044 - Arc<Mutex<T>>
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};

pub async fn concurrent_append(workers: usize, per_worker: usize) -> Vec<usize> {
    // Wrong: only worker 0's entries are produced.
    let _ = workers;
    let shared = Arc::new(Mutex::new(vec![0usize; per_worker]));
    shared.lock().unwrap().clone()
}
