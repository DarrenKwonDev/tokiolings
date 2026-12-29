// Reference solution for Exercise 063 - Manager Task
use tokio::sync::{mpsc, oneshot};

pub enum ManagerCommand {
    Increment { by: i64, reply: oneshot::Sender<i64> },
    Get { reply: oneshot::Sender<i64> },
}

pub async fn run_manager(mut rx: mpsc::Receiver<ManagerCommand>) -> i64 {
    let mut count = 0i64;
    while let Some(command) = rx.recv().await {
        match command {
            ManagerCommand::Increment { by, reply } => {
                count += by;
                let _ = reply.send(count);
            }
            ManagerCommand::Get { reply } => {
                let _ = reply.send(count);
            }
        }
    }
    count
}
