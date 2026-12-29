// Representative WRONG solution for Exercise 050 - Lock Contention과 Sharding
// This file exists only for grader verification; it must fail the tests.
use std::collections::HashMap;
use std::sync::Mutex;

pub struct ShardedCounter {
    shards: Vec<Mutex<HashMap<u64, u64>>>,
}

impl ShardedCounter {
    pub fn new(shards: usize) -> Self {
        let count = shards.max(1);
        let mut inner = Vec::new();
        for _ in 0..count {
            inner.push(Mutex::new(HashMap::new()));
        }
        Self { shards: inner }
    }

    pub fn add(&self, key: u64, delta: u64) {
        // Wrong: always writes into shard 0, but get() reads from key % shard_count.
        let mut map = self.shards[0].lock().unwrap();
        *map.entry(key).or_insert(0) += delta;
    }

    pub fn get(&self, key: u64) -> u64 {
        let index = (key as usize) % self.shards.len();
        let map = self.shards[index].lock().unwrap();
        map.get(&key).copied().unwrap_or(0)
    }

    pub fn total(&self) -> u64 {
        let mut total = 0u64;
        for shard in &self.shards {
            let map = shard.lock().unwrap();
            total += map.values().sum::<u64>();
        }
        total
    }

    pub fn shard_count(&self) -> usize {
        self.shards.len()
    }
}
