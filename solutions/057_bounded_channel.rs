// Reference solution for Exercise 057 - Bounded Channel
use tokio::sync::mpsc;

pub async fn fill_until_full(capacity: usize, attempts: usize) -> (usize, usize) {
    let capacity = capacity.max(1);
    let (tx, mut rx) = mpsc::channel::<usize>(capacity);
    let mut accepted = 0usize;
    for value in 0..attempts {
        match tx.try_send(value) {
            Ok(()) => accepted += 1,
            Err(mpsc::error::TrySendError::Full(_)) => break,
            Err(mpsc::error::TrySendError::Closed(_)) => break,
        }
    }
    let mut drained = 0usize;
    while rx.try_recv().is_ok() {
        drained += 1;
    }
    (accepted, drained)
}
