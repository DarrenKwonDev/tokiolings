// Representative WRONG solution for Exercise 004 - Scoped Threads
// This file exists only for grader verification; it must fail the tests.
use std::thread;

pub fn scoped_sum(values: &[i64]) -> i64 {
    if values.is_empty() {
        return 0;
    }
    let mid = values.len() / 2;
    thread::scope(|scope| {
        // Wrong: the element at `mid` is skipped.
        let left = scope.spawn(|| values[..mid].iter().sum::<i64>());
        let right = scope.spawn(|| values[mid + 1..].iter().sum::<i64>());
        left.join().unwrap() + right.join().unwrap()
    })
}
