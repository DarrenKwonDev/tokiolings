// Representative WRONG solution for Exercise 051 - Concurrent Key-Value Store
// This file exists only for grader verification; it must fail the tests.
use std::collections::HashMap;
use tokio::sync::RwLock;

pub struct KvStore {
    inner: RwLock<HashMap<String, String>>,
}

impl KvStore {
    pub fn new() -> Self {
        Self {
            inner: RwLock::new(HashMap::new()),
        }
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        self.inner.read().await.get(key).cloned()
    }

    pub async fn set(&self, key: &str, value: &str) {
        self.inner.write().await.insert(key.to_string(), value.to_string());
    }

    pub async fn delete(&self, key: &str) -> bool {
        self.inner.write().await.remove(key).is_some()
    }

    pub async fn len(&self) -> usize {
        self.inner.read().await.len()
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

    pub async fn compare_and_swap(
        &self,
        key: &str,
        expected: Option<&str>,
        new_value: &str,
    ) -> bool {
        // Wrong: overwrites whenever the key exists (or expected is None), ignoring the
        // actual current value, so stale CAS operations succeed and lose updates.
        let mut guard = self.inner.write().await;
        match expected {
            Some(_) => {
                if guard.contains_key(key) {
                    guard.insert(key.to_string(), new_value.to_string());
                    true
                } else {
                    false
                }
            }
            None => {
                guard.insert(key.to_string(), new_value.to_string());
                true
            }
        }
    }
}
