// Reference solution for Exercise 006 - Mutex와 MutexGuard
use std::sync::{Arc, Mutex};
use std::thread;

pub fn concurrent_counter(increments: usize, threads: usize) -> usize {
    if threads == 0 {
        return 0;
    }
    let counter = Arc::new(Mutex::new(0usize));
    let base = increments / threads;
    let remainder = increments % threads;
    let mut handles = Vec::with_capacity(threads);
    for idx in 0..threads {
        let counter = Arc::clone(&counter);
        let count = base + usize::from(idx < remainder);
        handles.push(thread::spawn(move || {
            for _ in 0..count {
                let mut guard = counter.lock().expect("counter mutex poisoned");
                *guard += 1;
            }
        }));
    }
    for handle in handles {
        handle.join().expect("counter worker panicked");
    }
    let total = *counter.lock().expect("counter mutex poisoned");
    total
}
