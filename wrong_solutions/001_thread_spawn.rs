// Representative WRONG solution for Exercise 001 - std::thread::spawn
// This file exists only for grader verification; it must fail the tests.
use std::thread::{self, ThreadId};

pub fn compute_on_thread() -> (u64, ThreadId) {
    // Wrong: computes on the caller thread and never spawns anything.
    (42, thread::current().id())
}
