// Representative WRONG solution for Exercise 006 - Mutex와 MutexGuard
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use std::thread;

pub fn concurrent_counter(increments: usize, threads: usize) -> usize {
    if threads == 0 {
        return 0;
    }
    // Wrong: each thread adds only the integer quotient, losing the remainder.
    let counter = Arc::new(Mutex::new(0usize));
    let mut handles = Vec::new();
    for _ in 0..threads {
        let counter = Arc::clone(&counter);
        let per_thread = increments / threads;
        handles.push(thread::spawn(move || {
            *counter.lock().unwrap() += per_thread;
        }));
    }
    for handle in handles {
        handle.join().unwrap();
    }
    let total = *counter.lock().unwrap();
    total
}
