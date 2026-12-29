// Representative WRONG solution for Exercise 055 - Sender clone
// This file exists only for grader verification; it must fail the tests.
use tokio::sync::mpsc;

pub async fn clone_senders(producers: usize, _per_producer: usize) -> Vec<usize> {
    // Wrong: forgets to drop the original sender, so the channel never closes when
    // there are no producers, and it never sends per-producer messages.
    let (tx, mut rx) = mpsc::channel(8);
    for id in 0..producers {
        let tx = tx.clone();
        tokio::spawn(async move {
            let _ = tx.send(id).await;
        });
    }
    let mut messages = Vec::new();
    while let Some(id) = rx.recv().await {
        messages.push(id);
    }
    messages.sort_unstable();
    messages
}
