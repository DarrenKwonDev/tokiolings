// Representative WRONG solution for Exercise 062 - enum 기반 Command
// This file exists only for grader verification; it must fail the tests.
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug)]
pub enum Command {
    Set { key: String, value: i32 },
    Get { key: String, reply: oneshot::Sender<Option<i32>> },
    Delete { key: String },
}

pub async fn run_store(
    mut rx: mpsc::Receiver<Command>,
    mut store: HashMap<String, i32>,
) -> HashMap<String, i32> {
    while let Some(command) = rx.recv().await {
        match command {
            Command::Set { key, value } => {
                store.insert(key, value);
            }
            Command::Get { key, reply } => {
                let _ = reply.send(store.get(&key).copied());
            }
            // Wrong: Delete is ignored, so deleted keys stay in the store.
            Command::Delete { key: _ } => {}
        }
    }
    store
}
