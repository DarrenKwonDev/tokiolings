// Reference solution for Exercise 004 - Scoped Threads
use std::thread;

pub fn scoped_sum(values: &[i64]) -> i64 {
    if values.is_empty() {
        return 0;
    }
    let mid = values.len() / 2;
    thread::scope(|scope| {
        let left = scope.spawn(|| values[..mid].iter().sum::<i64>());
        let right = scope.spawn(|| values[mid..].iter().sum::<i64>());
        left.join().expect("left worker panicked") + right.join().expect("right worker panicked")
    })
}
