// Reference solution for Exercise 064 - broadcast
use tokio::sync::broadcast;

pub async fn broadcast_values(
    values: Vec<i32>,
    subscribers: usize,
    capacity: usize,
) -> Result<Vec<Vec<i32>>, String> {
    if subscribers == 0 {
        return Ok(Vec::new());
    }
    let capacity = capacity.max(1);
    let (tx, _initial_rx) = broadcast::channel::<i32>(capacity);
    let mut handles = Vec::with_capacity(subscribers);
    for _ in 0..subscribers {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            let mut received = Vec::new();
            loop {
                match rx.recv().await {
                    Ok(value) => received.push(value),
                    Err(broadcast::error::RecvError::Lagged(skipped)) => {
                        return Err(format!("subscriber lagged by {skipped} messages"));
                    }
                    Err(broadcast::error::RecvError::Closed) => break,
                }
            }
            Ok::<Vec<i32>, String>(received)
        }));
    }

    for value in values {
        tx.send(value).map_err(|e| format!("broadcast send failed: {e}"))?;
    }
    drop(tx);

    let mut results = Vec::with_capacity(subscribers);
    for handle in handles {
        results.push(handle.await.map_err(|e| format!("subscriber task panicked: {e}"))??);
    }
    Ok(results)
}
