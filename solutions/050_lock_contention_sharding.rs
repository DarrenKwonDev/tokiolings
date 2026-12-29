// Reference solution for Exercise 050 - Lock Contention과 Sharding
use std::collections::HashMap;
use std::sync::Mutex;

pub struct ShardedCounter {
    shards: Vec<Mutex<HashMap<u64, u64>>>,
}

impl ShardedCounter {
    pub fn new(shards: usize) -> Self {
        let count = shards.max(1);
        let mut inner = Vec::with_capacity(count);
        for _ in 0..count {
            inner.push(Mutex::new(HashMap::new()));
        }
        Self { shards: inner }
    }

    fn shard(&self, key: u64) -> &Mutex<HashMap<u64, u64>> {
        let index = (key as usize) % self.shards.len();
        &self.shards[index]
    }

    pub fn add(&self, key: u64, delta: u64) {
        let mut map = self.shard(key).lock().expect("shard mutex poisoned");
        *map.entry(key).or_insert(0) += delta;
    }

    pub fn get(&self, key: u64) -> u64 {
        let map = self.shard(key).lock().expect("shard mutex poisoned");
        map.get(&key).copied().unwrap_or(0)
    }

    pub fn total(&self) -> u64 {
        let mut total = 0u64;
        for shard in &self.shards {
            let map = shard.lock().expect("shard mutex poisoned");
            total += map.values().sum::<u64>();
        }
        total
    }

    pub fn shard_count(&self) -> usize {
        self.shards.len()
    }
}
