// Representative WRONG solution for Exercise 045 - MutexGuard와 RAII
// This file exists only for grader verification; it must fail the tests.
use std::sync::Mutex;

pub fn push_then_measure(mutex: &Mutex<Vec<i32>>, value: i32) -> usize {
    let mut guard = mutex.lock().unwrap();
    guard.push(value);
    let len = guard.len();
    // Wrong: leaks the guard, so the mutex is never unlocked.
    std::mem::forget(guard);
    len
}
