// Reference solution for Exercise 067 - Actor-style Key-Value Store
use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

pub enum ActorCommand {
    Set { key: String, value: String },
    Get { key: String, reply: oneshot::Sender<Option<String>> },
    Delete { key: String, reply: oneshot::Sender<bool> },
    Len { reply: oneshot::Sender<usize> },
}

pub struct ActorHandle {
    tx: mpsc::Sender<ActorCommand>,
    join: tokio::task::JoinHandle<()>,
}

impl ActorHandle {
    pub fn spawn() -> Self {
        let (tx, rx) = mpsc::channel(16);
        let join = tokio::spawn(run_actor(rx));
        Self { tx, join }
    }

    pub async fn set(&self, key: &str, value: &str) -> Result<(), &'static str> {
        self.tx
            .send(ActorCommand::Set {
                key: key.to_string(),
                value: value.to_string(),
            })
            .await
            .map_err(|_| "actor stopped")
    }

    pub async fn get(&self, key: &str) -> Result<Option<String>, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Get {
                key: key.to_string(),
                reply,
            })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn delete(&self, key: &str) -> Result<bool, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Delete {
                key: key.to_string(),
                reply,
            })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn len(&self) -> Result<usize, &'static str> {
        let (reply, reply_rx) = oneshot::channel();
        self.tx
            .send(ActorCommand::Len { reply })
            .await
            .map_err(|_| "actor stopped")?;
        reply_rx.await.map_err(|_| "actor dropped reply")
    }

    pub async fn shutdown(self) -> Result<(), &'static str> {
        let ActorHandle { tx, join } = self;
        drop(tx);
        join.await.map_err(|_| "actor panicked")
    }
}

pub async fn run_actor(mut rx: mpsc::Receiver<ActorCommand>) {
    let mut store: HashMap<String, String> = HashMap::new();
    while let Some(command) = rx.recv().await {
        match command {
            ActorCommand::Set { key, value } => {
                store.insert(key, value);
            }
            ActorCommand::Get { key, reply } => {
                let _ = reply.send(store.get(&key).cloned());
            }
            ActorCommand::Delete { key, reply } => {
                let _ = reply.send(store.remove(&key).is_some());
            }
            ActorCommand::Len { reply } => {
                let _ = reply.send(store.len());
            }
        }
    }
}
