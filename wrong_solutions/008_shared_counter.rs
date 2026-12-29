// Representative WRONG solution for Exercise 008 - Shared Counter 종합 실습
// This file exists only for grader verification; it must fail the tests.
use std::sync::{Arc, Mutex};
use std::thread;

#[derive(Clone, Default)]
pub struct SharedCounter {
    inner: Arc<Mutex<usize>>,
}

impl SharedCounter {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn increment(&self, _amount: usize) {
        // Wrong: ignores the requested amount.
        let mut guard = self.inner.lock().unwrap();
        *guard += 1;
    }

    pub fn value(&self) -> usize {
        *self.inner.lock().unwrap()
    }
}

pub fn count_with_threads(threads: usize, per_thread: usize) -> usize {
    // This happens to return the right total, but the counter itself is broken.
    threads * per_thread
}
