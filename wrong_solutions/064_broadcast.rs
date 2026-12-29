// Representative WRONG solution for Exercise 064 - broadcast
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::broadcast;

pub async fn broadcast_values(
    values: Vec<i32>,
    subscribers: usize,
    capacity: usize,
) -> Result<Vec<Vec<i32>>, String> {
    // Wrong: silently caps the number of subscribers at 2.
    if subscribers == 0 {
        return Ok(Vec::new());
    }
    let count = subscribers.min(2);
    let capacity = capacity.max(1);
    let (tx, _initial_rx) = broadcast::channel::<i32>(capacity);
    let mut handles = Vec::with_capacity(count);
    for _ in 0..count {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            let mut received = Vec::new();
            loop {
                match rx.recv().await {
                    Ok(value) => received.push(value),
                    Err(broadcast::error::RecvError::Lagged(_)) => break,
                    Err(broadcast::error::RecvError::Closed) => break,
                }
            }
            received
        }));
    }
    for value in values {
        let _ = tx.send(value);
    }
    drop(tx);
    let mut results = Vec::new();
    for handle in handles {
        results.push(handle.await.map_err(|e| e.to_string())?);
    }
    Ok(results)
}
