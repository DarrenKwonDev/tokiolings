// Representative WRONG solution for Exercise 054 - Multiple Producers
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn merge_producers(inputs: Vec<Vec<i32>>) -> Vec<i32> {
    let (tx, mut rx) = mpsc::channel(4);
    let mut handles = Vec::new();
    for input in inputs {
        let tx = tx.clone();
        handles.push(tokio::spawn(async move {
            for value in input {
                if tx.send(value * 10).await.is_err() {
                    break;
                }
            }
        }));
    }
    // Wrong: the original tx is still alive, so rx.recv() never returns None.
    let mut results = Vec::new();
    while let Some(value) = rx.recv().await {
        results.push(value);
    }
    for handle in handles {
        handle.await.unwrap();
    }
    results.sort_unstable();
    results
}
