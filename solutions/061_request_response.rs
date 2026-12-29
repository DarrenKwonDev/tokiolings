// Reference solution for Exercise 061 - Request-Response
use tokio::sync::{mpsc, oneshot};

pub struct Request {
    pub value: i32,
    pub reply: oneshot::Sender<i32>,
}

pub async fn ask(requests: Vec<i32>) -> Result<Vec<i32>, &'static str> {
    let (tx, mut rx) = mpsc::channel::<Request>(4);
    let server = tokio::spawn(async move {
        while let Some(request) = rx.recv().await {
            let _ = request.reply.send(request.value * request.value);
        }
    });

    let mut replies = Vec::with_capacity(requests.len());
    for value in requests {
        let (reply_tx, reply_rx) = oneshot::channel();
        tx.send(Request { value, reply: reply_tx })
            .await
            .map_err(|_| "server stopped")?;
        replies.push(reply_rx);
    }
    drop(tx);

    let mut results = Vec::with_capacity(replies.len());
    for reply_rx in replies {
        results.push(reply_rx.await.map_err(|_| "server dropped reply")?);
    }
    server.await.map_err(|_| "server panicked")?;
    Ok(results)
}
