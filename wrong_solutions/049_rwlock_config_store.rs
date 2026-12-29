// Representative WRONG solution for Exercise 049 - RwLock
// This file exists only for grader verification; it must fail the tests.
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::{Barrier, Mutex};

// Wrong: a Mutex makes the two "readers" exclusive, so len_synchronized deadlocks
// at the barrier (detected by the test timeout).
pub struct ConfigStore {
    inner: Mutex<HashMap<String, String>>,
}

impl ConfigStore {
    pub fn new() -> Self {
        Self {
            inner: Mutex::new(HashMap::new()),
        }
    }

    pub async fn set(&self, key: &str, value: &str) {
        self.inner.lock().await.insert(key.to_string(), value.to_string());
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        self.inner.lock().await.get(key).cloned()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        let guard = self.inner.lock().await;
        let mut entries: Vec<(String, String)> = guard
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        entries.sort_by(|a, b| a.0.cmp(&b.0));
        entries
    }

    pub async fn len_synchronized(&self, barrier: Arc<Barrier>) -> usize {
        let guard = self.inner.lock().await;
        let len = guard.len();
        barrier.wait().await;
        len
    }
}
