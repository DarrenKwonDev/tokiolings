// Reference solution for Exercise 056 - 채널 종료와 Drop
use tokio::sync::mpsc;

pub async fn collect_after_close(values: Vec<i32>) -> (Vec<i32>, bool) {
    let (tx, mut rx) = mpsc::channel(2);
    let producer = tokio::spawn(async move {
        for value in values {
            tx.send(value).await.expect("receiver dropped early");
        }
        // tx drops here, closing the channel after buffered values are drained.
    });

    let mut collected = Vec::new();
    let mut closed = false;
    loop {
        match rx.recv().await {
            Some(value) => collected.push(value),
            None => {
                closed = true;
                break;
            }
        }
    }
    producer.await.expect("producer task panicked");
    (collected, closed)
}
