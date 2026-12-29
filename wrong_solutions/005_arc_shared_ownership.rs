// Representative WRONG solution for Exercise 005 - Arc와 공유 소유권
// This file exists only for grader verification; it must fail the tests.
use std::sync::Arc;
use std::thread;

pub fn spawn_readers(data: Vec<String>, thread_count: usize) -> (Vec<usize>, usize) {
    // Wrong: each thread receives its own deep-cloned Vec, so nothing is shared.
    let mut handles = Vec::new();
    for _ in 0..thread_count {
        let copy = data.clone();
        handles.push(thread::spawn(move || copy.len()));
    }
    let results = handles.into_iter().map(|h| h.join().unwrap()).collect();
    (results, 1)
}
