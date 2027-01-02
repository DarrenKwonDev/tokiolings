//! Exercise 056 - Lock Contention과 Sharding
//!
//! 학습 목표
//! 키를 여러 shard의 Mutex<HashMap<u64, u64>>로 분산하는 ShardedCounter를 구현해 경합을 줄인다.
//!
//! 요구사항
//! 1. new(shards)는 shards개의 shard를 만들되, 0이면 1개로 처리하시오.
//! 2. add(key, delta)는 key가 속한 shard의 HashMap에서 해당 key 값을 delta만큼 증가시키시오.
//! 3. get(key)는 해당 shard에서 key 값을 반환하시오(없으면 0).
//! 4. total()은 모든 shard의 값 합을 반환하시오.
//! 5. shard_count()는 실제 shard 수를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 공개 메서드를 변경하지 마시오.
//! - add와 get은 같은 key -> 같은 shard 매핑을 사용해야 하시오.

use std::collections::HashMap;
use std::sync::Mutex;
pub struct ShardedCounter {
    _private: (),
}

impl ShardedCounter {
    pub fn new(shards: usize) -> Self {
        let _ = shards;
        todo!()
    }

    pub fn add(&self, key: u64, delta: u64) {
        let _ = (key, delta);
        todo!()
    }

    pub fn get(&self, key: u64) -> u64 {
        let _ = key;
        todo!()
    }

    pub fn total(&self) -> u64 {
        todo!()
    }

    pub fn shard_count(&self) -> usize {
        todo!()
    }
}
