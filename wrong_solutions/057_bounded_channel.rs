// Representative WRONG solution for Exercise 057 - Bounded Channel
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn fill_until_full(capacity: usize, attempts: usize) -> (usize, usize) {
    // Wrong: an unbounded channel never reports Full, so every attempt is accepted.
    let capacity = capacity.max(1);
    let (tx, mut rx) = mpsc::unbounded_channel::<usize>();
    let _ = capacity;
    let mut accepted = 0usize;
    for value in 0..attempts {
        if tx.send(value).is_ok() {
            accepted += 1;
        }
    }
    let mut drained = 0usize;
    while rx.try_recv().is_ok() {
        drained += 1;
    }
    (accepted, drained)
}
