// Reference solution for Exercise 045 - MutexGuard와 RAII
use std::sync::Mutex;

pub fn push_then_measure(mutex: &Mutex<Vec<i32>>, value: i32) -> usize {
    let mut guard = mutex.lock().expect("mutex poisoned");
    guard.push(value);
    guard.len()
}
