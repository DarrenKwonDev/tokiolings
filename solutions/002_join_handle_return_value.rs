// Reference solution for Exercise 002 - JoinHandle과 반환값
use std::thread::{self, ThreadId};

pub fn run_and_collect<F>(f: F) -> (i32, ThreadId)
where
    F: FnOnce() -> i32 + Send + 'static,
{
    let handle = thread::spawn(move || (f(), thread::current().id()));
    handle.join().expect("worker thread panicked")
}
