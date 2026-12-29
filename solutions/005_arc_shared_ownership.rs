// Reference solution for Exercise 005 - Arc와 공유 소유권
use std::sync::{Arc, Barrier};
use std::thread;

pub fn spawn_readers(data: Vec<String>, thread_count: usize) -> (Vec<usize>, usize) {
    let shared = Arc::new(data);
    let barrier = Arc::new(Barrier::new(thread_count + 1));
    let handles: Vec<_> = (0..thread_count)
        .map(|_| {
            let data = Arc::clone(&shared);
            let barrier = Arc::clone(&barrier);
            thread::spawn(move || {
                barrier.wait();
                data.len()
            })
        })
        .collect();

    let owners = Arc::strong_count(&shared);
    barrier.wait();
    let results = handles
        .into_iter()
        .map(|handle| handle.join().expect("reader thread panicked"))
        .collect();
    (results, owners)
}
