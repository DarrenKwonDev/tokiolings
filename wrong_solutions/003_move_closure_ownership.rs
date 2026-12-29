// Representative WRONG solution for Exercise 003 - move closure와 소유권 이전
// This file exists only for grader verification; it must fail the tests.
use std::thread::{self, ThreadId};

pub fn move_string_into_thread(text: String) -> (String, ThreadId) {
    // Wrong: computes on the caller thread. It compiles, but does not transfer
    // ownership to a worker thread.
    (text, thread::current().id())
}
