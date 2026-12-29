// Reference solution for Exercise 059 - Producer-Consumer 시스템
use tokio::sync::mpsc;

pub async fn transform_pipeline(items: Vec<u64>, capacity: usize) -> Vec<u64> {
    let cap = capacity.max(1);
    let (input_tx, mut input_rx) = mpsc::channel::<u64>(cap);
    let (output_tx, mut output_rx) = mpsc::channel::<u64>(cap);

    let producer = tokio::spawn(async move {
        for item in items {
            if input_tx.send(item).await.is_err() {
                break;
            }
        }
        // input_tx drops here
    });

    let stage1 = tokio::spawn(async move {
        while let Some(value) = input_rx.recv().await {
            if output_tx.send(value * 2).await.is_err() {
                break;
            }
        }
        // output_tx drops here, closing the output channel
    });

    let mut results = Vec::new();
    while let Some(value) = output_rx.recv().await {
        results.push(value + 1);
    }
    producer.await.expect("producer task panicked");
    stage1.await.expect("stage1 task panicked");
    results
}
