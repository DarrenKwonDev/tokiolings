// Reference solution for Exercise 008 - Shared Counter 종합 실습
use std::sync::{Arc, Mutex};
use std::thread;

#[derive(Clone, Default)]
pub struct SharedCounter {
    inner: Arc<Mutex<usize>>,
}

impl SharedCounter {
    pub fn new() -> Self {
        Self {
            inner: Arc::new(Mutex::new(0)),
        }
    }

    pub fn increment(&self, amount: usize) {
        let mut guard = self.inner.lock().expect("counter mutex poisoned");
        *guard += amount;
    }

    pub fn value(&self) -> usize {
        *self.inner.lock().expect("counter mutex poisoned")
    }
}

pub fn count_with_threads(threads: usize, per_thread: usize) -> usize {
    let counter = SharedCounter::new();
    let mut handles = Vec::with_capacity(threads);
    for _ in 0..threads {
        let counter = counter.clone();
        handles.push(thread::spawn(move || {
            for _ in 0..per_thread {
                counter.increment(1);
            }
        }));
    }
    for handle in handles {
        handle.join().expect("counter worker panicked");
    }
    counter.value()
}
