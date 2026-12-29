// Reference solution for Exercise 049 - RwLock
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::{Barrier, RwLock};

pub struct ConfigStore {
    inner: RwLock<HashMap<String, String>>,
}

impl ConfigStore {
    pub fn new() -> Self {
        Self {
            inner: RwLock::new(HashMap::new()),
        }
    }

    pub async fn set(&self, key: &str, value: &str) {
        self.inner
            .write()
            .await
            .insert(key.to_string(), value.to_string());
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        self.inner.read().await.get(key).cloned()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        let guard = self.inner.read().await;
        let mut entries: Vec<(String, String)> = guard
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        entries.sort_by(|a, b| a.0.cmp(&b.0));
        entries
    }

    pub async fn len_synchronized(&self, barrier: Arc<Barrier>) -> usize {
        let guard = self.inner.read().await;
        let len = guard.len();
        // Two readers can be here at the same time because both hold read guards.
        barrier.wait().await;
        len
    }
}
