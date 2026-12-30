//! Exercise 049 - RwLock
//!
//! 학습 목표
//! tokio::sync::RwLock으로 동시 읽기가 가능한 ConfigStore를 구현한다.
//!
//! 요구사항
//! 1. ConfigStore::new로 빈 저장소를 만드시오.
//! 2. set은 key/value를 저장하고 기존 값을 덮어쓰시오.
//! 3. get은 key에 해당하는 값을 clone해 반환하시오.
//! 4. snapshot은 (key, value)를 key 오름차순으로 정렬해 반환하시오.
//! 5. len은 현재 저장된 항목 수를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 ConfigStore 공개 API를 변경하지 마시오.
//! - 내부 저장소는 tokio::sync::RwLock을 사용하시오.

use std::collections::HashMap;
use tokio::sync::RwLock;

pub struct ConfigStore {
    inner: RwLock<HashMap<String, String>>,
}

impl ConfigStore {
    pub fn new() -> Self {
        todo!()
    }

    pub async fn set(&self, key: &str, value: &str) {
        todo!()
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        todo!()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        todo!()
    }

    pub async fn len(&self) -> usize {
        todo!()
    }
}
