// Reference solution for Exercise 055 - Sender clone
use tokio::sync::mpsc;

pub async fn clone_senders(producers: usize, per_producer: usize) -> Vec<usize> {
    let (tx, mut rx) = mpsc::channel(8);
    let mut handles = Vec::with_capacity(producers);
    for id in 0..producers {
        let tx = tx.clone();
        handles.push(tokio::spawn(async move {
            for _ in 0..per_producer {
                if tx.send(id).await.is_err() {
                    break;
                }
            }
        }));
    }
    drop(tx);

    let mut messages = Vec::new();
    while let Some(id) = rx.recv().await {
        messages.push(id);
    }
    for handle in handles {
        handle.await.expect("producer task panicked");
    }
    messages.sort_unstable();
    messages
}
