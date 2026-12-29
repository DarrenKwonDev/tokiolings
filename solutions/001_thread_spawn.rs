// Reference solution for Exercise 001 - std::thread::spawn
use std::thread::{self, ThreadId};

pub fn compute_on_thread() -> (u64, ThreadId) {
    let handle = thread::spawn(|| (42, thread::current().id()));
    handle.join().expect("worker thread panicked")
}
