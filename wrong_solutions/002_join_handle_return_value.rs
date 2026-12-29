// Representative WRONG solution for Exercise 002 - JoinHandle과 반환값
// This file exists only for grader verification; it must fail the tests.
use std::thread::{self, ThreadId};

pub fn run_and_collect<F>(f: F) -> (i32, ThreadId)
where
    F: FnOnce() -> i32 + Send + 'static,
{
    // Wrong: invokes the closure on the caller thread.
    (f(), thread::current().id())
}
