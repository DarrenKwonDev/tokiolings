// Reference solution for Exercise 065 - watch
use tokio::sync::watch;

pub async fn watch_latest(
    updates: Vec<i32>,
    initial: i32,
    readers: usize,
) -> Result<Vec<i32>, String> {
    let (tx, _initial_rx) = watch::channel(initial);
    let mut handles = Vec::with_capacity(readers);
    for _ in 0..readers {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            // Wait until the sender is dropped; intermediate values may be skipped.
            while rx.changed().await.is_ok() {}
            *rx.borrow()
        }));
    }

    for value in updates {
        tx.send(value)
            .map_err(|e| format!("watch send failed: {e}"))?;
    }
    drop(tx);

    let mut results = Vec::with_capacity(readers);
    for handle in handles {
        results.push(handle.await.map_err(|e| format!("reader task panicked: {e}"))?);
    }
    Ok(results)
}
