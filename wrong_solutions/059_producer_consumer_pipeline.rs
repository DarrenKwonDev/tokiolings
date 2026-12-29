// Representative WRONG solution for Exercise 059 - Producer-Consumer 시스템
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn transform_pipeline(items: Vec<u64>, capacity: usize) -> Vec<u64> {
    let cap = capacity.max(1);
    let (input_tx, mut input_rx) = mpsc::channel::<u64>(cap);
    let (output_tx, mut output_rx) = mpsc::channel::<u64>(cap);
    // Wrong: keeps an extra output sender alive while collecting, so output_rx
    // never sees the channel close and the collector waits forever.
    let _leaked_sender = output_tx.clone();

    let producer = tokio::spawn(async move {
        for item in items {
            if input_tx.send(item).await.is_err() {
                break;
            }
        }
    });
    let stage1 = tokio::spawn(async move {
        while let Some(value) = input_rx.recv().await {
            if output_tx.send(value * 2).await.is_err() {
                break;
            }
        }
    });

    let mut results = Vec::new();
    while let Some(value) = output_rx.recv().await {
        results.push(value + 1);
    }
    producer.await.unwrap();
    stage1.await.unwrap();
    results
}
