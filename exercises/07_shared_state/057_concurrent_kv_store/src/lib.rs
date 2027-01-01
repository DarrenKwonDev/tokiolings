//! Exercise 057 - Concurrent Key-Value Store
//!
//! 학습 목표
//! tokio::sync::RwLock<HashMap> 기반 KV 저장소에 get/set/delete/snapshot과 원자적 compare_and_swap을 구현한다.
//!
//! 요구사항
//! 1. new로 빈 저장소를 만드시오.
//! 2. get은 값을 clone해 Option<String>으로 반환하시오.
//! 3. set은 값을 저장/덮어쓰기하시오.
//! 4. delete는 키가 있었으면 true, 없었으면 false를 반환하시오.
//! 5. len은 저장된 키 수를 반환하시오.
//! 6. snapshot은 (key, value)를 key 오름차순으로 정렬해 반환하시오.
//! 7. compare_and_swap은 write guard 안에서 현재 값과 expected를 비교해 같을 때만 new_value를 저장하고 true를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 KvStore의 공개 API를 변경하지 마시오.
//! - compare_and_swap의 비교와 쓰기는 하나의 write guard 안에서 수행하시오.

use std::collections::HashMap;
use tokio::sync::RwLock;

pub struct KvStore {
    inner: RwLock<HashMap<String, String>>,
}

impl KvStore {
    pub fn new() -> Self {
        todo!()
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        let _ = key;
        todo!()
    }

    pub async fn set(&self, key: &str, value: &str) {
        let _ = (key, value);
        todo!()
    }

    pub async fn delete(&self, key: &str) -> bool {
        let _ = key;
        todo!()
    }

    pub async fn len(&self) -> usize {
        todo!()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        todo!()
    }

    pub async fn compare_and_swap(
        &self,
        key: &str,
        expected: Option<&str>,
        new_value: &str,
    ) -> bool {
        let _ = (key, expected, new_value);
        todo!()
    }
}
