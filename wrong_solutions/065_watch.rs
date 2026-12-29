// Representative WRONG solution for Exercise 065 - watch
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::watch;

pub async fn watch_latest(
    updates: Vec<i32>,
    initial: i32,
    readers: usize,
) -> Result<Vec<i32>, String> {
    // Wrong: returns the initial value instead of the latest value.
    let (tx, _initial_rx) = watch::channel(initial);
    for value in updates {
        tx.send(value).map_err(|e| e.to_string())?;
    }
    drop(tx);
    Ok(vec![initial; readers])
}
