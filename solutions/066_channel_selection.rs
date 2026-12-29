// Reference solution for Exercise 066 - Channel Selection
use tokio::sync::mpsc;

pub async fn select_merge(a: Vec<i32>, b: Vec<i32>) -> Vec<i32> {
    let (tx_a, mut rx_a) = mpsc::channel::<i32>(4);
    let (tx_b, mut rx_b) = mpsc::channel::<i32>(4);

    let producer_a = tokio::spawn(async move {
        for value in a {
            if tx_a.send(value).await.is_err() {
                break;
            }
        }
    });
    let producer_b = tokio::spawn(async move {
        for value in b {
            if tx_b.send(value).await.is_err() {
                break;
            }
        }
    });

    let mut out = Vec::new();
    let mut open_a = true;
    let mut open_b = true;
    while open_a || open_b {
        tokio::select! {
            msg = rx_a.recv(), if open_a => {
                match msg {
                    Some(value) => out.push(value * 10),
                    None => open_a = false,
                }
            }
            msg = rx_b.recv(), if open_b => {
                match msg {
                    Some(value) => out.push(value * 100),
                    None => open_b = false,
                }
            }
        }
    }
    producer_a.await.expect("producer A panicked");
    producer_b.await.expect("producer B panicked");
    out
}
