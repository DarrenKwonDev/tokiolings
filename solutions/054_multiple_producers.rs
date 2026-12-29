// Reference solution for Exercise 054 - Multiple Producers
use tokio::sync::mpsc;

pub async fn merge_producers(inputs: Vec<Vec<i32>>) -> Vec<i32> {
    let (tx, mut rx) = mpsc::channel(4);
    let mut handles = Vec::with_capacity(inputs.len());
    for input in inputs {
        let tx = tx.clone();
        handles.push(tokio::spawn(async move {
            for value in input {
                if tx.send(value * 10).await.is_err() {
                    break;
                }
            }
            // This producer's tx clone is dropped here.
        }));
    }
    // Drop the original sender; otherwise the channel never closes.
    drop(tx);

    let mut results = Vec::new();
    while let Some(value) = rx.recv().await {
        results.push(value);
    }
    for handle in handles {
        handle.await.expect("producer task panicked");
    }
    results.sort_unstable();
    results
}
